# EventHub requirements and architecture

An organizer schedules a workshop. A participant can find it, reserve one seat, ask about policy and cancel. Every change must be visible through both the API and the dashboard. The [HTTP contract](openapi.json) defines JSON bodies, typed responses and access per operation.

|Use case|Guest|USER|ADMIN|
|---|---|---|---|
|Sign up, sign in|Yes|Yes|Yes|
|Search, view details, check venue times|No|Yes|Yes|
|Profile, registration history, chat, reserve or cancel seat|No|Own|Own|
|Dashboard|No|Upcoming events and own counts|System totals|
|Manage accounts, venues, events, rosters and inspect runs|No|No|Yes|

Public signup always creates USER. Member means either active role. Self uses the authenticated identity exclusively. Reject unrecognized fields. Normalize emails by trimming and lowercasing. Hash passwords with Argon2. Check JWT signature, expiry, active account and current role on every protected operation. Protect the last active admin. DELETE deactivates users, retires venues or cancels records while retaining history. Reject venue retirement with future bookings. Return JSON Error with a request ID for each failure. Use 409 for business conflicts, 422 for inconsistent inputs and 404 for inaccessible private records.

## Components

```mermaid
flowchart LR
 UI[Next.js App Router / React / TypeScript / Tailwind] --> API[FastAPI / Pydantic / JWT]
 API --> S[Shared services]
 API --> G[LangGraph]
 G <--> M[OpenAI compatible chat]
 G --> T[Typed business tools] --> S
 S --> DB[(PostgreSQL via SQLAlchemy)]
 G --> R[Policy retrieval] --> V[(pgvector)]
 PDF[PDF loader] --> C[Validate and chunk with overlap] --> E[OpenAI embeddings] --> V
 API --> L[structlog and OpenTelemetry]
 G --> L
 S --> L
```

Alembic owns schema changes. Store source hashes, pages and embedding configuration. Replace changed chunks atomically. Search by embedding similarity and cite filename and page. Treat text as evidence only. Missing evidence yields an explicit unknown answer. Missing provider configuration fails clearly.

## Data model

```mermaid
erDiagram
 users ||--o{ events : creates
 users ||--o{ registrations : holds
 venues ||--o{ events : hosts
 events ||--o{ registrations : receives
 users ||--o{ agent_sessions : owns
 agent_sessions ||--o{ agent_runs : groups
 agent_runs ||--o{ tool_calls : records
 knowledge_documents ||--o{ knowledge_chunks : contains
 users ||--o{ audit_logs : performs
```

Each row has a UUID id primary key. References are required foreign keys. Restrict deletion of referenced history.

|Table|Columns and invariants|
|---|---|
|users|name, unique email, password_hash, role USER or ADMIN, active|
|venues|name, location, positive capacity, active|
|events|title, description, venue_id, created_by references users, starts_at, ends_at, timezone, capacity, status. Derive date and time locally|
|registrations|user_id, event_id, registered_at, status. Unique user and event pair while CONFIRMED|
|agent_sessions|user_id, created_at, context scoped to owner|
|agent_runs|session_id, request_id unique per session, message, intent, final_response, status, latency_ms, error, started_at|
|tool_calls|run_id, position unique per run, tool, input, output, error, latency_ms|
|knowledge_documents|unique filename, source_hash, model, dimensions|
|knowledge_chunks|document_id, ordinal unique per document, page, text, embedding with matching dimensions|
|audit_logs|actor_id references users, action, target_id, timestamp, redacted change summary. Append only|

Use offset-aware RFC3339 instants stored as timestamptz. Require start before end. API date (YYYY-MM-DD) and time (HH:mm:ss) must match start in the IANA timezone. Clients default to configured Asia/Kolkata. Reject nonexistent wall times and use explicit offsets for ambiguous times. Weekend searches use the configured local Saturday through Monday exclusive, advancing to the next Saturday on weekdays. Include only starts strictly after now, including later today on weekends.

SCHEDULED bookings exclude overlapping [start,end) ranges for the same venue via a PostgreSQL exclusion constraint. Ignore the current record on edit. Adjacent slots are valid. Derive COMPLETED at end unless CANCELLED. Close signup and participant cancellation at start. Lock venue then event in consistent order for schedule changes. Require active venue and confirmed count ≤ event capacity ≤ venue capacity, both capacities positive. Reject invalidating venue edits. Lock event and recheck booking, eligibility, duplicates and seats on registration. Venue availability checks slots. Registration checks the existing reservation belongs to this event and counts remaining seats.

A new reservation is CONFIRMED. Self-cancellation sets CANCELLED and releases the seat. Rebooking creates a fresh row. Admin cancellation before start sets event CANCELLED and all confirmed rows EVENT_CANCELLED in one transaction and releases the slot. Log privileged changes transactionally. Emit an internal notification hook only after commit. External delivery is optional.

## Agent

A chatbot can describe how to register. The agent can reserve a seat through a permitted service and confirm the committed result. The model receives no SQL access, credentials or authority to choose identity.

```mermaid
flowchart TD
 A[Authenticate and load owned session] --> B[Classify intent and plan]
 B --> D{Next step}
 D -->|Discovery or action| T[Validate typed arguments and permissions]
 T --> S[Service transaction]
 D -->|Policy| R[Retrieve cited passages]
 R --> O[Observe and record result]
 S --> O
 O --> Q{More actions needed?}
 Q -->|Yes within budget| B
 Q -->|No| F[Return verified response]
 Q -->|Limit or failure| X[Stop and report]
 D -->|Ambiguous or missing| H[Ask for clarification]
```

State carries user_id, message, intent, tool_calls, tool_results, retrieved_documents and final_response. Use search_events and get_event_details for discovery. Admins may create_event, update_event and cancel_event. Use check_venue_availability before register_participant. Use cancel_registration for an owned seat. Use search_event_policy for FAQs. For conditional requests require positive policy evidence before a write. Require explicit intent and deduplicate retries by run and action. Limit to eight tool calls and 30 seconds per turn. Retry transient reads at most twice. Never claim success on uncertain commit.

## Acceptance

- Reject forged identity, expired tokens and cross-account access in API and tool tests. Redact private content and secrets from traces. Record sanitized request and response summaries, timestamps, actor, intent, ordered inputs and results, errors and latency by request and run ID.
- Under two simultaneous last-seat attempts exactly one commits. Forced failures roll back all dependent changes. Data survives restart.
- Record p95 API and retrieval latency on a fixed seed. Inspect query plans for venue ranges, event starts, registration lookups and vector similarity at realistic volume.
- Keep environment settings external. Test shared services independently from routes, graph and provider adapters. Require unit, integration, API, agent, retrieval and browser suites before release.
- Test keyboard access, labels, narrow screens, errors, loading, empty results and retry on protected pages. Refresh affected views after writes.

