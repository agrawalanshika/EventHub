# EventHub API

Use Python 3.13, uv and Docker Compose. Run commands from backend. The first setup creates random local credentials and a persistent PostgreSQL 17 volume. Port 55482 is bound to loopback. Keep .env private and retain it with the volume. configure.py refuses to overwrite an existing file.

## Chat input and output checks

EventHub uses NeMo Guardrails 0.25.0 with the local IORails engine and its built-in regex input and output flows. No model weights, training or provider credentials are needed for the checks. Install with `uv sync --locked`. Edit [the rules](app/guardrails/config.yml) and restart the API to change patterns.

- The input check runs before a chat thread or agent run is written. It blocks selected instruction overrides, privilege requests, requests for bulk private data and sensitive text formats.
- Both checks look for email addresses, credential assignments, bearer tokens, some phone formats and 16-digit card-like sequences. Output checks also inspect error text and citation filenames for known disclosure patterns such as connection strings and stack traces.
- A blocked new turn returns HTTP 422 and rolls back its database transaction. The browser clears rejected text. Replays and history recheck assistant content. Previously stored messages are not deleted. Runtime check failures return HTTP 503. Invalid startup configuration prevents API startup.
- Pattern matching can miss paraphrases and unrecognized formats or reject legitimate text. It does not verify facts, classify every off-topic request or replace authorization. No tool, retrieval or dialog rails are enabled.

Run `uv run pytest tests/test_guardrails.py -q` with the isolated test database. The [NeMo regex guide](https://docs.nvidia.com/nemo/guardrails/v0.25.0/configure-guardrails/guardrail-catalog/third-party/regex) describes the rule options.

## First setup on a fresh checkout

```sh
uv sync --locked
uv run python configure.py
docker compose up -d --wait
docker compose exec -T db createdb -U postgres eventhub_test
uv run alembic upgrade head
uv run python -m app.rag setup
uv run python -m app.rag ingest --corpus demo
```

The development database is eventhub. The separate eventhub_test database is used by pytest. The initial migration requires btree_gist. The Compose database owner is for local development only.

## Administrator

Run once on an empty development database. Enter a name, email and unique password of 10–128 characters in the terminal. The password prompt hides input. Public signup creates a USER. Only an existing administrator can add further administrators through the API.

```sh
uv run python -m app.cli bootstrap
```

Migration 005 adds event categories and bookmarks. For the website use `uv run python -m app.catalog` to add missing listings from the local catalog of 32 fictional events and 18 venues. See the live API docs for discovery, bookmarks, administrator metrics and traces. The static contract documents the core endpoints.

For a smaller alternative, optionally run `uv run python -m app.cli seed` after bootstrap to create a demo hall and one upcoming workshop with a single seat. Date calculations use EVENT_TIMEZONE, default Asia/Kolkata.

## Normal startup

```sh
docker compose up -d --wait
uv run alembic upgrade head
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Visit [interactive API docs](http://127.0.0.1:8000/docs). POST to /api/auth/login with email and password, then paste the access_token value into Authorize. Tokens expire after one hour. Use GET /api/auth/me to verify identity. GET /health checks the process and GET /ready checks database access.

Create a venue as ADMIN, then use its id to create an event. Send ISO timestamps with explicit UTC offsets. The local date and time must match starts_at in the event timezone. A DELETE operation cancels, deactivates or retires a record while preserving history.

Stop the foreground server with Ctrl+C. Run `docker compose stop` to stop PostgreSQL while retaining data.

## Verification

```sh
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run pyright app
uv run alembic current
```

The suite migrates the local test database, uses synthetic accounts and keeps test records for inspection. Avoid manual changes to test administrators. The suite checks that the only initial administrator cannot be removed.


## Chat API

POST /api/chat requires a bearer token and a JSON message. Omit session_id to start a thread. Include the returned session_id for a follow-up. Within an existing thread, retry with the same X-Request-ID UUID and unchanged message to retrieve a recorded response. Each answer carries session_id, request_id, run_id, final_response and citations. Citations contain a filename and one-based page number when supported by indexed evidence. Replaying a request and reading history return the original citations. GET /api/chat/sessions lists owned sessions. GET /api/chat/sessions/{id} returns ordered messages and responses.

The backend sends the message, local date and recent result titles to the configured inference service. The service can propose event searches, details, scheduling changes or availability checks. Participant writes require an explicit command verified by the server. The server validates arguments and reads the account from the authenticated request. A turn has a 30-second budget and an eight-call ceiling. Results come from PostgreSQL. For admin creation, review the proposed event fields and reply "confirm creation" in the same session to save. Other messages discard the pending draft.

No provider is enabled by default. CHAT_MODEL is empty and requests outside the supported commands return a configuration error until a compatible model service is available. Provider responses are simulated only in tests. No training, hosted requests or paid fallback are part of setup.


## Multi-step event commands

The following commands run through LangGraph without an inference service. Sign in and POST a message to /api/chat. For follow-ups, include the session_id from the response. Supply a fresh UUID in X-Request-ID for each new turn and preserve that value when retrying the same request.

| Message | Behavior |
|---|---|
| Find an AI workshop this weekend. | Search upcoming local Saturday and Sunday events. Return up to ten numbered matches. |
| Register me for the available workshop. | Use the single result from the same session, check its booking and reserve one seat. |
| Find an AI workshop this weekend and register me. | Search, check and register in one turn if there is exactly one match. |
| Register me for 2 | Select the second event when several matched. |
| Register me for EVENT_ID | Reserve a seat using an explicit event UUID. |
| Cancel my registration | Cancel your own seat for the current event. |
| Check availability for EVENT_ID | Check the existing venue booking and remaining seats. |
| Check venue VENUE_ID from START to END | Check a proposed time slot. Use ISO 8601 timestamps with offsets. |
| Update event EVENT_ID capacity to 20 | Admin only. Review and reply "confirm update". |
| Cancel event EVENT_ID | Admin only. Review and reply "confirm event cancellation". |

Replace EVENT_ID and VENUE_ID with UUIDs. A confirmed event cancellation closes registrations and releases the venue. Registration checks exclude the target booking from venue conflicts. A second eligibility check runs under an event row lock. Notification hooks receive committed changes internally. External notifications are disabled.

For a local demo, bootstrap the administrator and run the optional seed command above. The isolated tests create their own fixtures and require no development accounts. Run the scenario suite with the following command.

    uv run pytest tests/test_operations.py -q


## Policy knowledge base

Run these commands from backend after the first setup. PostgreSQL 17 includes pgvector in the pinned Compose image. On an existing installation run docker compose up -d --wait and apply migrations before indexing. Keep the existing data volume.

    uv run python -m app.rag setup
    uv run python -m app.rag demo
    uv run python -m app.rag ingest --corpus demo
    uv run python -m app.rag search --corpus demo "How do I change my email?"
    uv run python -m app.rag ask --corpus demo "What is the cancellation policy?"

Setup verifies or downloads approximately 24 MB of pinned [MiniLM encoder files](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) to the ignored .models/minilm directory. The default settings are EMBEDDING_MODEL=all-MiniLM-L6-v2 and EMBEDDING_DIMENSIONS=384. The encoder runs on CPU using ONNX Runtime. After setup the default commands work offline. No model training or hosted inference is required.

The demo command rewrites only documents/demo. All examples are synthetic. Each corpus requires event_policy.pdf, registration_policy.pdf, cancellation_policy.pdf, venue_policy.pdf, attendance_policy.pdf and faq.pdf. Place approved searchable PDFs in documents/official and explicitly select --corpus official to ingest or query that collection. Official queries never fall back to demo passages. Keep private PDFs out of version control.

Ingestion checks the SHA-256 digest, encoder configuration and pipeline version for each document. Changes replace the affected chunks in a single transaction. Missing, encrypted, unreadable or wrongly labeled documents abort the batch. Scans need text extraction before import. The chunker uses 80 words with 16 words of overlap, staying within page boundaries. The local encoder rejects passages longer than 256 tokens. Rerun ingestion after changing model or dimensions. The database has HNSW cosine indexes for 384 and 1536 dimensions.

Search returns ranked passages with scores. Ask returns a cited excerpt or declines when the evidence is weak. The similarity and term filters are heuristics. Review the cited page for important decisions. The optional --use-chat flag asks a configured model to select a passage and only returns source text. It can send the question and passages to that service. The default runs without a chat model. Policy chat uses the local extractive answer path by default.

Run uv run pytest tests/test_knowledge.py -q for the knowledge tests. The real encoder and test database are required. The optional chat selection test uses controlled responses.

## Policy-aware chat

The chat endpoint reads POLICY_CORPUS from backend/.env. The default is demo. Select official only after indexing the approved documents. The two collections stay separate. Changing the configuration requires an API restart. No chat model is needed for the examples below.

After signing in, send each message to POST /api/chat. Retain the first session_id on subsequent requests.

1. Find an AI workshop this weekend.
2. Register me for the available workshop.
3. What is the cancellation policy?

The third turn returns a passage and a citation without changing the registration. The assistant keeps the selected event in session context. A follow-up such as "How many seats are left?" reads current database values. Administrators can inspect the most recent 100 summaries through GET /api/agent-runs or retrieve one through GET /api/agent-runs/{id}. The summaries omit chat text and tool inputs.

For a single conditional turn, use a separate available workshop or a fresh participant.

> Find an AI workshop this weekend and register me only if cancellation is free.

The agent searches first. Multiple matches require a numbered selection. It then retrieves cancellation evidence, checks the venue and seats, and attempts registration under a row lock. A policy check cannot initiate a write. The supported condition is free participant cancellation before the event starts. Only the reviewed demo PDF version and relevant page satisfy this check automatically. A fee, changed document, unreviewed official policy or missing evidence stops registration. A new version requires review of the condition in app/tools/rag_tools.py. Never copy the demo decision to an official policy without checking its terms and applicability.

Chat records and trace entries are retained even if no business data changes. Policy passages are never interpreted as commands. The ingestion lock keeps evidence stable until the registration transaction finishes.
