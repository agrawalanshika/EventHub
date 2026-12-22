# Roadmap coverage

Pending paths and tests are planned. Design review covers scope only.

Section | Item | Phase | Artifact | Evidence or planned check | Status
---|---|---|---|---|---
1 | 1. Project Overview | 1 | docs/ROADMAP.md | Design review | Reviewed
2 | 2. Project Objectives | 1 | docs/ROADMAP.md | Design review | Reviewed
2 | Build an end-to-end event-management application. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Provide authentication and role-based access. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Support event and venue management. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Support participant registration and cancellation. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Introduce an Agentic AI assistant for natural-language operations. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Implement controlled tool calling through LangGraph. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Implement multi-step event-management workflows. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Build an event-management knowledge base using RAG. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Provide semantic search over event policies and FAQs. | 8 | docs/TEST_PLAN.md | Release regression | Pending
2 | Add dashboard, agent activity logging, testing, and deployment. | 8 | docs/TEST_PLAN.md | Release regression | Pending
3 | 3. Functional Requirements | 1 | docs/ROADMAP.md | Design review | Reviewed
3 | User registration and login | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | JWT authentication | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Password hashing | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Role-based access control | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | User profile and identity | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Create, view, update, and cancel events | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Search and filter events | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Set event date/time | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Assign venue | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Set capacity | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Track event status | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Create and manage venues | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Store venue capacity and location | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Check venue availability for a requested time | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Register participant | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Cancel registration | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Check registration status | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | View registrations | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Validate event capacity | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Prevent duplicate registration | 2 | backend/app | backend/tests/test_backend.py | Implemented
3 | Understand natural-language requests | 3 | backend/app/agent | backend/tests/test_chat.py | Live test pending
3 | Select appropriate tools | 3 | backend/app/agent | backend/tests/test_chat.py | Live test pending
3 | Maintain agent state | 3 | backend/app/agent | backend/tests/test_chat.py | Offline verified
3 | Execute multi-step workflows | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
3 | Return results to the user | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
3 | Ingest event policy and FAQ documents | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
3 | Chunk documents | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
3 | Generate embeddings | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
3 | Store vectors | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
3 | Perform semantic search | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
3 | Answer policy/knowledge questions | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
3 | Dashboard | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
3 | Event pages | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
3 | Registration pages | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
3 | Venue information | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
3 | AI chat interface | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
3 | Basic statistics | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
3 | Agent activity/observability view | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
4 | 4. User Roles | 1 | docs/ROADMAP.md | Design review | Reviewed
4 | ADMIN                                   Full management            manage venues, view | 2 | backend/app | backend/tests/test_backend.py | Implemented
4 | USER                                    Event participation        register, cancel registration, use | 2 | backend/app | backend/tests/test_backend.py | Implemented
5 | 5. High-Level Architecture | 1 | docs/ROADMAP.md | Design review | Reviewed
5 | Frontend Layer – dashboard, event pages, registration pages, AI chat. | 1 | docs/DESIGN.md | Design review | Designed
5 | API Layer – FastAPI endpoints and authentication. | 1 | docs/DESIGN.md | Design review | Designed
5 | Agent Layer – LangGraph workflow, agent state, tool selection. | 1 | docs/DESIGN.md | Design review | Designed
5 | Tool/Service Layer – event, venue, registration, notification, and RAG tools. | 1 | docs/DESIGN.md | Design review | Designed
5 | Storage Layer – PostgreSQL for transactional data and pgvector/vector storage for knowledge. | 1 | docs/DESIGN.md | Design review | Designed
5 | Observability Layer – agent requests, tool calls, errors, and latency. | 1 | docs/DESIGN.md | Design review | Designed
6 | 6. Technology Stack | 1 | docs/ROADMAP.md | Design review | Reviewed
6 | Frontend                                               Next.js / React | 1 | docs/DESIGN.md | Design review | Designed
6 | UI                                                     Tailwind CSS | 1 | docs/DESIGN.md | Design review | Designed
6 | Backend                                                Python + FastAPI | 1 | docs/DESIGN.md | Design review | Designed
6 | Validation                                             Pydantic | 1 | docs/DESIGN.md | Design review | Designed
6 | ORM                                                    SQLAlchemy | 1 | docs/DESIGN.md | Design review | Designed
6 | Database                                               PostgreSQL | 1 | docs/DESIGN.md | Design review | Designed
6 | Vector Search                                          pgvector | 1 | docs/DESIGN.md | Design review | Designed
6 | Agent Framework                                        LangGraph | 1 | docs/DESIGN.md | Design review | Designed
6 | LLM                                                   OpenAI / compatible LLM | 1 | docs/DESIGN.md | Design review | Designed
6 | Embeddings                                            OpenAI embeddings | 1 | docs/DESIGN.md | Design review | Designed
6 | RAG                                                   LangChain or custom retrieval pipeline | 1 | docs/DESIGN.md | Design review | Designed
6 | Authentication                                        JWT | 1 | docs/DESIGN.md | Design review | Designed
6 | Password Security                                     bcrypt or Argon2 | 1 | docs/DESIGN.md | Design review | Designed
6 | Migrations                                            Alembic | 1 | docs/DESIGN.md | Design review | Designed
6 | Testing                                               Pytest | 1 | docs/DESIGN.md | Design review | Designed
6 | E2E Testing                                           Playwright | 1 | docs/DESIGN.md | Design review | Designed
6 | Logging                                               Python logging / structlog | 1 | docs/DESIGN.md | Design review | Designed
6 | Observability                                         OpenTelemetry / LangSmith | 1 | docs/DESIGN.md | Design review | Designed
6 | Package Management                                    uv | 1 | docs/DESIGN.md | Design review | Designed
6 | Version Control                                       Git + GitHub | 1 | docs/DESIGN.md | Design review | Designed
6 | Containerization                                      Docker | 1 | docs/DESIGN.md | Design review | Designed
6 | Deployment                                            Docker-based cloud deployment | 1 | docs/DESIGN.md | Design review | Designed
7 | 7. Database Design | 1 | docs/ROADMAP.md | Design review | Reviewed
7 | users | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | users.id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | users.name | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | users.unique email | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | users.password_hash | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | users.role USER or ADMIN | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | users.active | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | venues | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | venues.id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | venues.name | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | venues.location | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | venues.positive capacity | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | venues.active | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.title | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.description | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.venue_id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.created_by references users | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.starts_at | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.ends_at | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.timezone | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.capacity | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.status | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.date | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | events.time | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | registrations | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | registrations.id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | registrations.user_id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | registrations.event_id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | registrations.registered_at | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | registrations.status | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | agent_sessions | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_sessions.id | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_sessions.user_id | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_sessions.created_at | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_sessions.context scoped to owner | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.id | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.session_id | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.request_id unique per session | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.message | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.intent | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.final_response | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.status | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.latency_ms | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.error | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | agent_runs.started_at | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls.id | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls.run_id | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls.position unique per run | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls.tool | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls.input | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls.output | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls.error | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | tool_calls.latency_ms | 3 | backend/app/models | backend/tests/test_chat.py | Offline verified
7 | knowledge_documents | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_documents.id | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_documents.unique filename | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_documents.source_hash | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_documents.model | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_documents.dimensions | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_chunks | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_chunks.id | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_chunks.document_id | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_chunks.ordinal unique per document | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_chunks.page | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_chunks.text | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | knowledge_chunks.embedding with matching dimensions | 5 | backend/app/models/knowledge.py | backend/tests/test_knowledge.py | Verified locally
7 | audit_logs | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | audit_logs.id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | audit_logs.actor_id references users | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | audit_logs.action | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | audit_logs.target_id | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | audit_logs.timestamp | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
7 | audit_logs.redacted change summary | 2 | backend/app/models | backend/tests/test_backend.py | Implemented
8 | 8. Backend Project Structure | 1 | docs/ROADMAP.md | Design review | Reviewed
8 | backend/ | 2 | backend/app | Repository review | Implemented
8 | ├── app/ | 2 | backend/app | Repository review | Implemented
8 | │   ├── main.py | 2 | backend/app | Repository review | Implemented
8 | │   ├── api/ | 2 | backend/app | Repository review | Implemented
8 | │   │    ├── auth.py | 2 | backend/app | Repository review | Implemented
8 | │   │    ├── users.py | 2 | backend/app | Repository review | Implemented
8 | │   │    ├── events.py | 2 | backend/app | Repository review | Implemented
8 | │   │    ├── venues.py | 2 | backend/app | Repository review | Implemented
8 | │   │    ├── registrations.py | 2 | backend/app | Repository review | Implemented
8 | │  │   └── chat.py | 3 | backend/app/api | backend/tests/test_chat.py | Implemented
8 | │  ├── core/ | 2 | backend/app | Repository review | Implemented
8 | │  │   ├── config.py | 2 | backend/app | Repository review | Implemented
8 | │  │   ├── security.py | 2 | backend/app | Repository review | Implemented
8 | │  │   └── logging.py | 7 | backend/app/core | backend/tests/test_frontend_api.py and source review | Implemented
8 | │  ├── models/ | 2 | backend/app | Repository review | Implemented
8 | │  ├── schemas/ | 2 | backend/app | Repository review | Implemented
8 | │  ├── services/ | 2 | backend/app | Repository review | Implemented
8 | │  ├── agent/ | 3 | backend/app/agent | backend/tests/test_chat.py | Implemented
8 | │  │   ├── graph.py | 3 | backend/app/agent | backend/tests/test_chat.py | Implemented
8 | │  │   ├── state.py | 3 | backend/app/agent | backend/tests/test_chat.py | Implemented
8 | │  │   ├── nodes.py | 3 | backend/app/agent | backend/tests/test_chat.py | Implemented
8 | │  │   └── prompts.py | 3 | backend/app/agent | backend/tests/test_chat.py | Implemented
8 | │  ├── tools/ | 3 | backend/app/tools | backend/tests/test_chat.py | Implemented
8 | │  │   ├── event_tools.py | 3 | backend/app/tools | backend/tests/test_chat.py | Implemented
8 | │  │   ├── venue_tools.py | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
8 | │  │   ├── registration_tools.py | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
8 | │  │   └── rag_tools.py | 6 | backend/app/tools | backend/tests/test_operations.py | API verified
8 | │  ├── rag/ | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
8 | │  │   ├── loader.py | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
8 | │  │   ├── chunker.py | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
8 | │  │   ├── embeddings.py | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
8 | │  │   ├── retriever.py | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
8 | │  │   └── pipeline.py | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
8 | │  ├── db/ | 2 | backend/app | Repository review | Implemented
8 | │  └── observability/ | 7 | backend/app/observability | backend/tests/test_frontend_api.py and source review | Implemented
8 | ├── tests/ | 2 | backend/tests | Repository review | Implemented
8 | ├── documents/ | 5 | backend/documents | backend/tests/test_knowledge.py | Verified locally
8 | ├── .env | 2 | backend/.env.example | Repository review | Implemented
8 | ├── pyproject.toml | 2 | backend/pyproject.toml | Repository review | Implemented
8 | ├── Dockerfile | 8 | backend/Dockerfile | Phase review | Pending
8 | └── README.md | 2 | backend/README.md | Repository review | Implemented
9 | 9. API Requirements | 1 | docs/ROADMAP.md | Design review | Reviewed
9 | POST /api/auth/register | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | POST /api/auth/login | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | GET /api/auth/me | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | POST /api/events | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | GET /api/events | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | GET /api/events/{id} | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | PUT /api/events/{id} | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | DELETE /api/events/{id} | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | POST /api/venues | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | GET /api/venues | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | GET /api/venues/{id} | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | PUT /api/venues/{id} | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | POST /api/events/{id}/register | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | DELETE /api/events/{id}/register | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | GET /api/events/{id}/registrations | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | GET /api/registrations/me | 2 | docs/openapi.json → backend/app/api | backend/tests/test_backend.py + test_contract.py | Implemented
9 | POST /api/chat | 3 | docs/openapi.json → backend/app/api | backend/tests/test_chat.py | Live test pending
10 | 10. Agentic AI Architecture | 1 | docs/ROADMAP.md | Design review | Reviewed
10 | search_events | 3 | backend/app/tools | backend/tests/test_chat.py | Offline verified
10 | create_event | 3 | backend/app/tools | backend/tests/test_chat.py | Offline verified
10 | update_event | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
10 | cancel_event | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
10 | check_venue_availability | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
10 | register_participant | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
10 | cancel_registration | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
10 | get_event_details | 3 | backend/app/tools | backend/tests/test_chat.py | Offline verified
10 | search_event_policy | 6 | backend/app/tools | backend/tests/test_operations.py | API verified
10 | user_id | 3 | backend/app/agent/state.py | backend/tests/test_chat.py | Offline verified
10 | message | 3 | backend/app/agent/state.py | backend/tests/test_chat.py | Offline verified
10 | intent | 3 | backend/app/agent/state.py | backend/tests/test_chat.py | Offline verified
10 | tool_calls | 3 | backend/app/agent/state.py | backend/tests/test_chat.py | Offline verified
10 | tool_results | 3 | backend/app/agent/state.py | backend/tests/test_chat.py | Offline verified
10 | retrieved_documents | 3 | backend/app/agent/state.py | backend/tests/test_chat.py | Offline verified
10 | final_response | 3 | backend/app/agent/state.py | backend/tests/test_chat.py | Offline verified
11 | 11. Core Agent Workflow | 1 | docs/ROADMAP.md | Design review | Reviewed
12 | 12. RAG & Knowledge Architecture | 1 | docs/ROADMAP.md | Design review | Reviewed
12 | Policy / FAQ Documents | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | Document Loader | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | Text Extraction | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | Chunking | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | Embedding Model | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | PostgreSQL + pgvector | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | Semantic Search | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | Relevant Chunks | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | LLM | 5 | backend/app/rag | backend/tests/test_knowledge.py | Selector tested with doubles, live inference pending
12 | Grounded Answer | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | Suggested knowledge documents: | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
12 | event_policy.pdf | 5 | backend/documents/demo/event_policy.pdf | backend/tests/test_knowledge.py | Verified locally
12 | registration_policy.pdf | 5 | backend/documents/demo/registration_policy.pdf | backend/tests/test_knowledge.py | Verified locally
12 | cancellation_policy.pdf | 5 | backend/documents/demo/cancellation_policy.pdf | backend/tests/test_knowledge.py | Verified locally
12 | venue_policy.pdf | 5 | backend/documents/demo/venue_policy.pdf | backend/tests/test_knowledge.py | Verified locally
12 | attendance_policy.pdf | 5 | backend/documents/demo/attendance_policy.pdf | backend/tests/test_knowledge.py | Verified locally
12 | faq.pdf | 5 | backend/documents/demo/faq.pdf | backend/tests/test_knowledge.py | Verified locally
13 | 13. Business Tool vs RAG Routing | 1 | docs/ROADMAP.md | Design review | Reviewed
13 | Transactional request               Business tools                 register_participant() | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
13 | Event discovery                     Business tools                 search_events() | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
13 | Venue availability                  Business tools                 check_venue_availability() | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
13 | Policy/FAQ question                 RAG                            search_event_policy() | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
13 | Hybrid request                      Multiple tools + RAG           search → policy → registration | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
14 | 14. Frontend Requirements | 1 | docs/ROADMAP.md | Design review | Reviewed
14 | /login – authentication | 7 | frontend/app/login | frontend/e2e/eventhub.spec.ts | Implemented
14 | /register – account creation | 7 | frontend/app/register | frontend/e2e/eventhub.spec.ts | Implemented
14 | /dashboard – overview and statistics | 7 | frontend/app/dashboard | frontend/e2e/eventhub.spec.ts | Implemented
14 | /events – event search/filter/list | 7 | frontend/app/events | frontend/e2e/eventhub.spec.ts | Implemented
14 | /events/[id] – event details | 7 | frontend/app/events/[id] | frontend/e2e/eventhub.spec.ts | Implemented
14 | /venues – venue information | 7 | frontend/app/venues | frontend/e2e/eventhub.spec.ts | Implemented
14 | /registrations – participant registrations | 7 | frontend/app/registrations | frontend/e2e/eventhub.spec.ts | Implemented
14 | /ai-assistant – natural-language assistant | 7 | frontend/app/ai-assistant | frontend/e2e/eventhub.spec.ts | Commands and local retrieval
14 | /admin/users – user management | 7 | frontend/app/admin/users | frontend/e2e/eventhub.spec.ts | Implemented
14 | /admin/agent-activity – agent observability | 7 | frontend/app/admin/agent-activity | frontend/e2e/eventhub.spec.ts | Implemented
15 | 15. Logging & Observability | 1 | docs/ROADMAP.md | Design review | Reviewed
15 | Request ID / Agent run ID | 7 | frontend | backend/tests/test_frontend_api.py and source review | Implemented
15 | User ID | 7 | frontend | backend/tests/test_frontend_api.py and source review | Implemented
15 | Timestamp | 7 | frontend | backend/tests/test_frontend_api.py and source review | Implemented
15 | User request | 7 | frontend | backend/tests/test_frontend_api.py and source review | Summary only
15 | Detected intent | 7 | frontend | backend/tests/test_frontend_api.py and source review | Implemented
15 | Tool selected | 7 | frontend | backend/tests/test_frontend_api.py and source review | Implemented
15 | Tool input | 7 | frontend | backend/tests/test_frontend_api.py and source review | Summary only
15 | Tool output | 7 | frontend | backend/tests/test_frontend_api.py and source review | Summary only
15 | Latency | 7 | frontend | backend/tests/test_frontend_api.py and source review | Implemented
15 | Errors | 7 | frontend | backend/tests/test_frontend_api.py and source review | Implemented
15 | Final response | 7 | frontend | backend/tests/test_frontend_api.py and source review | Summary only
16 | 16. Non-Functional Requirements | 1 | docs/ROADMAP.md | Design review | Reviewed
16 | Password hashing | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | JWT | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | RBAC | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Input validation | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Authorization checks | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Exception handling | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Tool failure handling | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Retry handling | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Database transaction management | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | API latency tracking | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Database indexing | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Efficient vector retrieval | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Clean architecture | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Service layer | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Separation of agent/tools/business logic | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Environment-based configuration | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Unit tests | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Integration tests | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | API tests | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | Agent tests | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | RAG tests | 8 | docs/TEST_PLAN.md | Release regression | Pending
16 | End-to-end tests | 8 | docs/TEST_PLAN.md | Release regression | Pending
17 | 17. Eight-Week Implementation Roadmap | 1 | docs/ROADMAP.md | Design review | Reviewed
17 | Week 1 – Requirements & Architecture | 1 | docs/DESIGN.md | Design review | Designed
17 | Understand event-management domain, users, roles, and use cases. | 1 | docs/DESIGN.md | Design review | Designed
17 | Understand Agentic AI versus a normal chatbot. | 1 | docs/DESIGN.md | Design review | Designed
17 | Define functional and non-functional requirements. | 1 | docs/DESIGN.md | Design review | Designed
17 | Design system architecture, database ER diagram, APIs, and agent workflow. | 1 | docs/DESIGN.md | Design review | Designed
17 | Deliverables: requirements, architecture, database design, API design. | 1 | docs/DESIGN.md | Design review | Designed
17 | Week 2 – Backend Foundation | 2 | backend/app | backend/tests/test_backend.py | Implemented
17 | Set up Python, uv, FastAPI, PostgreSQL, SQLAlchemy, and Alembic. | 2 | backend/app | backend/tests/test_backend.py | Implemented
17 | Implement authentication and role management. | 2 | backend/app | backend/tests/test_backend.py | Implemented
17 | Implement user, venue, and event CRUD APIs. | 2 | backend/app | backend/tests/test_backend.py | Implemented
17 | Implement registration APIs and validation. | 2 | backend/app | backend/tests/test_backend.py | Implemented
17 | Deliverable: working non-AI event-management backend. | 2 | backend/app | backend/tests/test_backend.py | Implemented
17 | Week 3 – Agent Foundation | 3 | backend/app/agent | backend/tests/test_chat.py | Live test pending
17 | Integrate an LLM. | 3 | backend/app/agent | backend/tests/test_chat.py | Live test pending
17 | Learn structured output and tool calling. | 3 | backend/app/agent | backend/tests/test_chat.py | Offline verified
17 | Create LangGraph state, nodes, and edges. | 3 | backend/app/agent | backend/tests/test_chat.py | Offline verified
17 | Implement search_events(), create_event(), and get_event_details(). | 3 | backend/app/agent | backend/tests/test_chat.py | Offline verified
17 | Week 4 – Event Operations Agent | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
17 | Add registration and cancellation tools. | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
17 | Add venue availability. | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
17 | Add event update/cancel tools. | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
17 | Implement and test multi-step agent workflows. | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
17 | Week 5 – Event Knowledge RAG | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
17 | Prepare event, registration, cancellation, venue, and attendance policies. | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
17 | Implement document loading and chunking. | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
17 | Generate embeddings. | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
17 | Store vectors in pgvector. | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
17 | Implement semantic retrieval. | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
17 | Week 6 – Agent + RAG | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
17 | Expose policy retrieval as an agent tool. | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
17 | Route transactional requests to business tools. | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
17 | Route knowledge questions to RAG. | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
17 | Test combined tool + RAG workflows. | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
17 | Week 7 – Frontend & Observability | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
17 | Build login and dashboard. | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
17 | Build event and registration pages. | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
17 | Build AI chat interface. | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
17 | Track agent requests, tool calls, results, latency, and errors. | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
17 | Week 8 – Testing & Deployment | 8 | docs/TEST_PLAN.md | Release regression | Pending
17 | Perform unit, integration, agent, RAG, API, and end-to-end testing. | 8 | docs/TEST_PLAN.md | Release regression | Pending
17 | Improve error handling and reliability. | 8 | docs/TEST_PLAN.md | Release regression | Pending
17 | Containerize with Docker. | 8 | docs/TEST_PLAN.md | Release regression | Pending
17 | Deploy the complete application. | 8 | docs/TEST_PLAN.md | Release regression | Pending
18 | 18. Recommended Development Sequence | 1 | docs/ROADMAP.md | Design review | Reviewed
18 | 1. Understand requirements and use cases. | 1 | docs/DESIGN.md | Design review | Designed
18 | 2. Design database and architecture. | 1 | docs/DESIGN.md | Design review | Designed
18 | 3. Build normal FastAPI backend and PostgreSQL operations. | 2 | backend/app | backend/tests/test_backend.py | Implemented
18 | 4. Implement authentication and role-based access. | 2 | backend/app | backend/tests/test_backend.py | Implemented
18 | 5. Expose business operations as controlled tools. | 3 | backend/app/agent | backend/tests/test_chat.py | Offline verified
18 | 6. Build the LangGraph agent. | 3 | backend/app/agent | backend/tests/test_chat.py | Offline verified
18 | 7. Connect the agent to event-management tools. | 4 | backend/app/tools | backend/tests/test_operations.py | Verified via commands
18 | 8. Build and test the RAG pipeline. | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
18 | 9. Connect RAG to the agent. | 6 | backend/app/agent | backend/tests/test_operations.py | API verified
18 | 10. Build frontend dashboard and AI chat. | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
18 | 11. Add observability and testing. | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
18 | 12. Deploy the complete system. | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | 19. MVP Scope | 1 | docs/ROADMAP.md | Design review | Reviewed
19 | The MVP should prove one complete natural-language event-management workflow. | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | Login → AI Chat → Search Event → Check Availability → Register → Confirmation | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | MVP features: | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | Create event | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | View/search events | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | Register for an event | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | Cancel registration | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | Check venue availability | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | AI event assistant | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | Basic authentication | 8 | docs/TEST_PLAN.md | Release regression | Pending
19 | Basic policy RAG | 8 | docs/TEST_PLAN.md | Release regression | Pending
20 | 20. Final Demonstration Scenario | 1 | docs/ROADMAP.md | Design review | Reviewed
20 | 1. User logs into the application. | 8 | docs/TEST_PLAN.md | backend/tests/test_operations.py (test_complete_conversation) | API verified, UI pending
20 | 2. User asks: “Find an AI workshop this weekend.” | 8 | docs/TEST_PLAN.md | backend/tests/test_operations.py (test_complete_conversation) | API verified, UI pending
20 | 3. Agent calls the event search tool. | 8 | docs/TEST_PLAN.md | backend/tests/test_operations.py (test_complete_conversation) | API verified, UI pending
20 | 4. User asks: “Register me for the available workshop.” | 8 | docs/TEST_PLAN.md | backend/tests/test_operations.py (test_complete_conversation) | API verified, UI pending
20 | 5. Agent checks availability and calls the registration tool. | 8 | docs/TEST_PLAN.md | backend/tests/test_operations.py (test_complete_conversation) | API verified, UI pending
20 | 6. User asks: “What is the cancellation policy?” | 8 | docs/TEST_PLAN.md | backend/tests/test_operations.py (test_complete_conversation) | API verified, UI pending
20 | 7. Agent calls the RAG/policy tool and returns the relevant answer. | 8 | docs/TEST_PLAN.md | backend/tests/test_operations.py (test_complete_conversation) | API verified, UI pending
20 | 8. Dashboard shows the event, registration, and agent activity. | 8 | docs/TEST_PLAN.md | backend/tests/test_operations.py (test_complete_conversation) | API verified, UI pending
21 | 21. Example Multi-Step Agent Workflow | 1 | docs/ROADMAP.md | Design review | Reviewed
21 | User: | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
21 | "Find an AI workshop this weekend and register me." | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
21 | Step 1 → Understand request | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
21 | Step 2 → search_events() | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
21 | Step 3 → Identify matching event | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
21 | Step 4 → check_venue_availability() | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
21 | Step 5 → register_participant() | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
21 | Step 6 → Observe tool result | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
21 | Step 7 → Return confirmation | 4 | backend/app/agent/nodes.py | backend/tests/test_operations.py | Verified via commands
22 | 22. MVP vs Future Enhancements | 1 | docs/ROADMAP.md | Design review | Reviewed
22 | Event CRUD | 2 | backend/app | backend/tests/test_backend.py | Implemented
22 | Event recommendations | — | docs/ROADMAP.md | — | Optional
22 | Registration | 2 | backend/app | backend/tests/test_backend.py | Implemented
22 | Automated notifications | — | docs/ROADMAP.md | — | Optional
22 | Venue availability | 2 | backend/app | backend/tests/test_backend.py | Implemented
22 | Calendar/external integrations | — | docs/ROADMAP.md | — | Optional
22 | Single agent | 3 | backend/app/agent | backend/tests/test_chat.py | Offline verified
22 | Multi-agent workflows | — | docs/ROADMAP.md | — | Optional
22 | Basic RAG | 5 | backend/app/rag | backend/tests/test_knowledge.py | Verified locally
22 | Advanced event knowledge assistant | — | docs/ROADMAP.md | — | Optional
22 | AI chat | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
22 | Voice-based event assistant | — | docs/ROADMAP.md | — | Optional
22 | Basic dashboard | 7 | frontend | frontend/e2e/eventhub.spec.ts | Implemented
22 | Advanced analytics and reporting | — | docs/ROADMAP.md | — | Optional
23 | 23. Project Learning Path for Interns | 1 | docs/ROADMAP.md | Design review | Reviewed
23 | Python | 2 | backend/app | API and DB tests | Learning
23 | OOP | 2 | backend/app | API and DB tests | Learning
23 | FastAPI | 2 | backend/app | API and DB tests | Learning
23 | REST APIs | 2 | docs/openapi.json | API and DB tests | Learning
23 | PostgreSQL | 2 | backend/app | API and DB tests | Learning
23 | SQLAlchemy | 2 | backend/app | API and DB tests | Learning
23 | Authentication | 2 | backend/app | API and DB tests | Learning
23 | LLM | 3 | backend/app/agent | Graph tests | Learning
23 | Prompt Engineering | 3 | backend/app/agent | Graph tests | Learning
23 | Structured Output | 3 | backend/app/agent | Graph tests | Learning
23 | Tool Calling | 3 | backend/app/agent | Graph tests | Learning
23 | LangGraph | 3 | backend/app/agent | Graph tests | Learning
23 | Agent State | 3 | backend/app/agent | Graph tests | Learning
23 | Multi-step Agents | 4 | backend/app/tools | §21 trace | Learning
23 | Embeddings | 5 | backend/app/rag | Retrieval tests | Learning
23 | Vector Database | 5 | backend/app/rag | Retrieval tests | Learning
23 | RAG | 5 | backend/app/rag | Retrieval tests | Learning
23 | Agent + RAG | 6 | backend/app/agent | §20 API | Learning
23 | Frontend | 7 | frontend | Playwright | Learning
23 | Logging | 7 | backend/app/observability | Playwright | Learning
23 | Testing | 8 | backend/tests | Release regression | Learning
23 | Docker | 8 | deployment | Release regression | Learning
23 | Deployment | 8 | deployment | Release regression | Learning
24 | 24. Definition of Done | 1 | docs/ROADMAP.md | Design review | Reviewed
24 | Users can securely log in and receive role-appropriate access. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | Admins can create, update, search, and cancel events. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | Venues and availability are validated. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | Users can register and cancel registrations. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | AI agent can select and execute controlled tools. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | Agent can complete at least one multi-step workflow. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | RAG can answer event-policy questions from indexed documents. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | Dashboard and AI chat are functional. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | Agent runs, tool calls, errors, and latency are logged. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | Unit, integration, agent, RAG, and E2E tests are implemented. | 8 | docs/TEST_PLAN.md | Release regression | Pending
24 | Application can be containerized and deployed. | 8 | docs/TEST_PLAN.md | Release regression | Pending
