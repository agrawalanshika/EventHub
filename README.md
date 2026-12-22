# EventHub

EventHub manages venues, schedules and registrations. The FastAPI backend is available for local development. The chat API includes session history and controlled event tools. The [event commands](backend/README.md#multi-step-event-commands) work without an LLM. Broader natural-language routing requires a configured model service. The [policy knowledge base](backend/README.md#policy-knowledge-base) supports offline search and answers with page citations. Chat can [check a cancellation condition](backend/README.md#policy-aware-chat) before registering a participant. Open the [local website](http://127.0.0.1:3000) or follow the [frontend setup and browser tests](frontend/README.md).

See [backend setup and testing](backend/README.md) and [local API documentation](http://127.0.0.1:8000/docs).

Start with [requirements, roles and diagrams](docs/DESIGN.md), [OpenAPI](docs/openapi.json), [test plan](docs/TEST_PLAN.md), [coverage](docs/COVERAGE.md) and [progress](docs/PROGRESS.md). The [source roadmap](docs/ROADMAP.md) is preserved for reference.

## Run with Docker

One command starts the database (Postgres + pgvector), the API and the website. Needs Docker Desktop and a `backend/.env` file (create it once with `cd backend && python configure.py`, then set `CHAT_BASE_URL`, `CHAT_MODEL` and `CHAT_API_KEY` for the AI assistant; see `backend/.env.example`).

```sh
docker compose up --build
```

Open http://127.0.0.1:3000 (API docs at http://127.0.0.1:8000/docs). On first start the containers apply migrations, index the policy PDFs and load the demo catalog of events and venues.

To create the first administrator, set these when you start (only used if no administrator exists yet):

```sh
ADMIN_EMAIL=you@example.com ADMIN_PASSWORD='a-long-password' docker compose up --build
```

| Setting | Purpose | Default |
|---|---|---|
| `WEB_PORT`, `BACKEND_PORT` | Host ports | 3000, 8000 |
| `SEED_CATALOG=0` | Skip the demo events and venues | on |
| `ADMIN_NAME` | Name for the first administrator | Administrator |

Data lives in the `eventhub_data` volume. `docker compose down` keeps it and `docker compose down -v` deletes it. The database is not published to the host, and ports bind to 127.0.0.1 only. For a public deployment put the website behind HTTPS and use a strong `JWT_SECRET`.

## Verify the design

Install Git, uv and Python 3.9 for the documentation check. From the EventHub root in PowerShell or a POSIX shell run

```sh
uv run --no-project --python 3.9 --with openapi-spec-validator==0.7.2 python scripts/check.py
```

The check validates OpenAPI and compares the design and coverage ledger with the roadmap. No database or keys are needed. View Mermaid diagrams in a compatible Markdown viewer.

