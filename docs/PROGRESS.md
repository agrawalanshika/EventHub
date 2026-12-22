# Phase 1 complete

Started from an empty directory. Initialized with `git init -b main`. Reviewed the supplied 14-page PDF and used its Appendix A transcription for coverage. No existing code or migrations.

Delivered README, environment templates, ignore rules, design, API specification, verification plan and coverage ledger. Supporting operations cover profile editing, user administration, availability, retirement, statistics and run inspection. Defaults include eight tool calls and a 30-second turn limit.

## Verification

```powershell
uv run --no-project --python 3.9 --with openapi-spec-validator==0.7.2 --with pypdf==5.9.0 python scripts/check.py --init
uv run --no-project --python 3.9 --with openapi-spec-validator==0.7.2 python scripts/check.py
```

Initial generation validated 28 operations including all 17 required, 24 sections, 10 pages, 9 tools, 7 state fields and 10 tables. Generated 449 rows. Use only the second command for repeat checks. The first creates a new ledger and refuses to overwrite one.

No Phase 1 blockers. Application builds, database migrations, runtime tests, model calls and deployment remain unverified and out of scope for this phase.

## Phase 2 complete

The FastAPI service uses PostgreSQL 17, SQLAlchemy, Alembic, Pydantic, Argon2 and signed JWTs. The implementation includes 16 required non-chat operations, nine supporting operations, two health probes, audit records and local administration commands. See [backend instructions](../backend/README.md) for setup, exact checks and startup commands. Configuration was generated locally without creating any development accounts.

### Verification record

- Initialized both development and isolated test databases at revision 001. The test suite applied migrations to a fresh eventhub_test database.
- Ran the backend verification commands. All 15 tests passed, including concurrency, cancellation rollback, role changes, invalid inputs and route parity. Ruff passed with 20 formatted files. Pyright reported zero errors and warnings. The lock check passed.
- Compared the following query before and after restart. Five registration rows and the latest timestamp matched. Later reruns add synthetic rows.

```sh
docker compose exec -T db psql -U postgres -d eventhub_test -Atc "SELECT count(*),max(registered_at) FROM registrations"
docker compose restart db
docker compose up -d --wait
docker compose exec -T db psql -U postgres -d eventhub_test -Atc "SELECT count(*),max(registered_at) FROM registrations"
```

- Live localhost smoke checks returned ready at /ready and HTTP 200 at /docs. The development administrator remains unconfigured until the owner selects credentials. No cloud services were deployed.

## Phase 3 implemented, live inference pending

Revision 002 adds agent_sessions, agent_runs and tool_calls. The LangGraph workflow, typed event tools, authenticated chat and history endpoints, request replay protection, bounded execution and confirmation workflow are in place. See backend/README.md for API behavior. The workshop seed now avoids collisions with an earlier demo still in progress.

From backend, ran uv lock --check, python -m alembic upgrade head, python -m alembic current, python -m pytest -q --tb=short, ruff check ., ruff format --check . and python -m pyright app. All 26 tests passed using PostgreSQL. Formatting passed for 31 files. No lint or type errors. Restarted local API version 0.3.0 and verified readiness and OpenAPI routes.

The model adapter was tested with controlled HTTP responses only. No live inference service was selected. Natural-language accuracy and a live end-to-end provider request remain unverified. The server returns 503 when no model is configured.

## Phase 4 complete

Added update_event, cancel_event, check_venue_availability, register_participant and cancel_registration. Implemented explicit commands, clarification for ambiguous results, admin confirmation, first-turn request replay protection and post-commit internal notification hooks. The command path works without a model. A live LLM is still unconfigured.

From backend, ran python -m pytest -q --tb=short before changes (26 passed) and after (34 passed). The eight new PostgreSQL integration tests include the exact section 21 request and section 20 through registration, ordered tool evidence, one committed registration, stale capacity, sold-out events, clarification, denied actions, slot conflicts, invalid venues, replay and rollback. The existing provider contract test now uses a paraphrase to exercise the adapter independently of command parsing.

Ran python -m pyright app (zero issues), ruff check ., ruff format --check ., uv lock --check and python -m alembic current. No schema changes required. API version 0.4.0. Next, recheck the suite and begin the policy document pipeline.

## Phase 5 complete

No official PDFs were supplied. Six two-page demonstration documents are in backend/documents/demo. Official material has its own directory and isolated retrieval scope. The local MiniLM encoder generates 384-dimensional embeddings. The standalone answer function returns source excerpts with citations. Live chat selection is optional and unverified. No external inference was used.

The existing PostgreSQL 17.12 volume was retained when switching to the pgvector image. The test registration count remained 70 across the switch. Migration 003 created knowledge_documents, knowledge_chunks and HNSW indexes.

Verification from backend

    docker compose up -d --wait
    uv run alembic upgrade head
    uv run python -m app.rag setup
    uv run python -m app.rag demo
    uv run python -m app.rag ingest --corpus demo
    uv run python -m app.rag ingest --corpus demo
    uv run python -m app.rag ask --corpus demo "What is the cancellation policy?"
    uv run pytest -q --tb=short
    uv run pyright app
    uv run ruff check .
    uv run ruff format --check .
    uv lock --check

The first import wrote 12 chunks. The repeat skipped all six unchanged documents. Direct CLI retrieval cited cancellation_policy.pdf page 1. All six topic checks returned the expected first document and page using real embeddings. Tests covered replacement, rollback, unsupported questions, vector shape, missing credentials and separation of source collections. The full suite passed 43 tests, up from 34. Type checking passed. Next, recheck the suite and implement policy routing in Phase 6.

## Phase 6 complete

Integrated search_event_policy, cited answers, session history and replay, policy-aware registration and admin run summaries. The API uses the Phase 5 local MiniLM encoder and PostgreSQL. Only the reviewed demo cancellation policy supports automated free-cancellation decisions. Missing or unreviewed policies stop the write. No hosted chat model was used.

From backend, ran python -m pytest -q --tb=short before changes (43 passed) and after (52 passed), uv lock --check, python -m alembic upgrade head, python -m alembic current (004), python -m pyright app (zero errors and warnings), ruff check . and ruff format --check . (52 files). The restarted API reported ready and version 0.6.0. Migration 004 stores citations with each run.

The integration suite covers all five routing cases, the complete section 20 API conversation, admin-only summaries, replay and failed conditions including misleading PDF instructions. Successful conditional requests traced search, policy, availability and registration. Tests used real embeddings and an isolated local database. The browser demo and live generative model check remain pending. Next, verify the backend and start Phase 7.

## Phase 7

Implemented the approved green landing page and ten application pages. The production Next.js build uses the FastAPI service for discovery, profiles, bookmarks, registration, venue and event management, chat and admin activity. Migration 005 adds categories and bookmarks. Trace summaries limit sensitive content and metrics are per process. Chat uses commands and local policy retrieval. Hosted language generation remains unconfigured.

Verification passed with npm run build, 55 backend tests, Pyright and three Playwright scenarios using an isolated database. See [browser checks](TEST_PLAN.md#phase-7-browser-checks) and [local setup](../frontend/README.md).

## Remaining

8. Run release tests, demonstrate and prepare deployment. Live deployment requires authorization.

