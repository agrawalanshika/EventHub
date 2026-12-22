# Project roadmap

```text
Agentic AI Smart Event Management System
Complete Project Roadmap, Requirements, Architecture, Tools & Technology
                          8-Week Implementation & Training Plan



          Based on the uploaded Infosys Agentic AI Smart Event Management roadmap





1. Project Overview
The Agentic AI Smart Event Management System is a web-based application that allows users to manage
common event-management operations through both traditional UI workflows and natural-language
interaction. The AI agent understands a user's request, determines the required action, selects an appropriate
tool, executes the backend operation, observes the result, and returns a final response.

Core interaction:

     User → AI Assistant → LangGraph Agent → Tool Selection → Backend Service → Database → Agent →
     Response

The initial scope covers event creation, event search, venue availability, participant registration, event
cancellation, event information retrieval, authentication, RAG-based event knowledge, dashboard
functionality, logging, testing, and deployment.



2. Project Objectives
●   Build an end-to-end event-management application.
●   Provide authentication and role-based access.
●   Support event and venue management.
●   Support participant registration and cancellation.
●   Introduce an Agentic AI assistant for natural-language operations.
●   Implement controlled tool calling through LangGraph.
●   Implement multi-step event-management workflows.
●   Build an event-management knowledge base using RAG.
●   Provide semantic search over event policies and FAQs.
●   Add dashboard, agent activity logging, testing, and deployment.



3. Functional Requirements
Authentication & Users
●   User registration and login
●   JWT authentication
●   Password hashing
●   Role-based access control
●   User profile and identity

Event Management
●   Create, view, update, and cancel events
●   Search and filter events
●   Set event date/time
●   Assign venue
●   Set capacity
●   Track event status

Venue Management
● Create and manage venues
● Store venue capacity and location

● Check venue availability for a requested time

Registration
●   Register participant
●   Cancel registration
●   Check registration status
●   View registrations
●   Validate event capacity
●   Prevent duplicate registration

Agentic AI
●   Understand natural-language requests
●   Select appropriate tools
●   Maintain agent state
●   Execute multi-step workflows
●   Return results to the user

RAG & Knowledge
●   Ingest event policy and FAQ documents
●   Chunk documents
●   Generate embeddings
●   Store vectors
●   Perform semantic search
●   Answer policy/knowledge questions

Dashboard & Reporting
●   Dashboard
●   Event pages
●   Registration pages
●   Venue information
●   AI chat interface
●   Basic statistics
●   Agent activity/observability view



4. User Roles
 Role                                    Main Access                Responsibilities
                                                                    Create/update/cancel events,
 ADMIN                                   Full management            manage venues, view
                                                                    registrations, view agent activity
                                                                    Search events, view events,
 USER                                    Event participation        register, cancel registration, use
                                                                    AI assistant



5. High-Level Architecture
     ┌───────────────────────────────────────────────────────────┐
     │                      FRONTEND                       │
     │ Login │ Dashboard │ Events │ Registration │ AI Chat │


     └───────────────────────────┬───────────────────────────────┘
                                   │ REST API
                                   ▼
     ┌───────────────────────────────────────────────────────────┐
     │                        FASTAPI                            │
     │ Authentication │ Event API │ Venue API │ Registration API │
     └───────────────────────────┬───────────────────────────────┘
                                   │
                   ┌──────────────┴──────────────┐
                   ▼                               ▼
            ┌───────────────┐                   ┌───────────────┐
            │   LangGraph   │              │   Services     │
            │     Agent     │              │ Event/Venue/ │
            │               │              │ Registration │
            └───────┬───────┘                   └───────┬───────┘
                    │                              │
            ┌───────┴──────────┐                         │
            ▼                    ▼                   ▼
       Business Tools        RAG Tool          PostgreSQL
            │                  │
            │                  ▼
            │              pgvector
            │                  │
            └──────────┬───────┘
                       ▼
                   Tool Results
                       │
                       ▼
                    Agent
                       │
                       ▼
                  Final Response
     
              Observability: logs, tool calls, latency, errors

Architecture Layers
●   Frontend Layer – dashboard, event pages, registration pages, AI chat.
●   API Layer – FastAPI endpoints and authentication.
●   Agent Layer – LangGraph workflow, agent state, tool selection.
●   Tool/Service Layer – event, venue, registration, notification, and RAG tools.
●   Storage Layer – PostgreSQL for transactional data and pgvector/vector storage for knowledge.
●   Observability Layer – agent requests, tool calls, errors, and latency.



6. Technology Stack
Layer                                                  Recommended Technology
Frontend                                               Next.js / React
UI                                                     Tailwind CSS
Backend                                                Python + FastAPI
Validation                                             Pydantic
ORM                                                    SQLAlchemy
Database                                               PostgreSQL
Vector Search                                          pgvector
Agent Framework                                        LangGraph

LLM                                                   OpenAI / compatible LLM
Embeddings                                            OpenAI embeddings
RAG                                                   LangChain or custom retrieval pipeline
Authentication                                        JWT
Password Security                                     bcrypt or Argon2
Migrations                                            Alembic
Testing                                               Pytest
E2E Testing                                           Playwright
Logging                                               Python logging / structlog
Observability                                         OpenTelemetry / LangSmith
Package Management                                    uv
Version Control                                       Git + GitHub
Containerization                                      Docker
Deployment                                            Docker-based cloud deployment



7. Database Design
Initial database schema:

Table                            Main Fields                           Purpose
users                            id, name, email, password_hash,       Authentication and roles
                                 role
venues                           id, name, capacity, location          Venue information
events                           id, title, description, date, time,   Event management
                                 venue_id, capacity, status,
                                 created_by
registrations                    id, user_id, event_id,                Participant registration
                                 registered_at, status
Recommended production additions:

●   agent_sessions
●   agent_runs
●   tool_calls
●   knowledge_documents
●   knowledge_chunks
●   audit_logs

Relationships:

     User ───< Registration >─── Event ─── Venue



8. Backend Project Structure
     backend/
     ├── app/
     │   ├── main.py
     │   ├── api/
     │   │    ├── auth.py
     │   │    ├── users.py
     │   │    ├── events.py
     │   │    ├── venues.py
     │   │    ├── registrations.py


     │  │   └── chat.py
     │  ├── core/
     │  │   ├── config.py
     │  │   ├── security.py
     │  │   └── logging.py
     │  ├── models/
     │  ├── schemas/
     │  ├── services/
     │  ├── agent/
     │  │   ├── graph.py
     │  │   ├── state.py
     │  │   ├── nodes.py
     │  │   └── prompts.py
     │  ├── tools/
     │  │   ├── event_tools.py
     │  │   ├── venue_tools.py
     │  │   ├── registration_tools.py
     │  │   └── rag_tools.py
     │  ├── rag/
     │  │   ├── loader.py
     │  │   ├── chunker.py
     │  │   ├── embeddings.py
     │  │   ├── retriever.py
     │  │   └── pipeline.py
     │  ├── db/
     │  └── observability/
     ├── tests/
     ├── documents/
     ├── .env
     ├── pyproject.toml
     ├── Dockerfile
     └── README.md



9. API Requirements
Authentication
● POST /api/auth/register
● POST /api/auth/login
● GET /api/auth/me

Events
●   POST /api/events
●   GET /api/events
●   GET /api/events/{id}
●   PUT /api/events/{id}
●   DELETE /api/events/{id}

Venues
●   POST /api/venues
●   GET /api/venues
●   GET /api/venues/{id}
●   PUT /api/venues/{id}

Registrations
●   POST /api/events/{id}/register
●   DELETE /api/events/{id}/register
●   GET /api/events/{id}/registrations
●   GET /api/registrations/me

AI
● POST /api/chat



10. Agentic AI Architecture
The LLM should not directly access PostgreSQL. The agent uses controlled tools that call business services.

     LLM → LangGraph Agent → Tool → Business Service → PostgreSQL

Initial Agent Tools
●   search_events()
●   create_event()
●   update_event()
●   cancel_event()
●   check_venue_availability()
●   register_participant()
●   cancel_registration()
●   get_event_details()
●   search_event_policy()

Agent State
     AgentState
     ├── user_id
     ├── message
     ├── intent
     ├── tool_calls
     ├── tool_results
     ├── retrieved_documents
     └── final_response



11. Core Agent Workflow
     User Request
          ↓
     Agent understands goal
          ↓
     Determine required action
          ↓
     Business tool or RAG tool?
        /                     \
     Business Tool           RAG Tool
        ↓                      ↓
     Service Layer       Vector Search
        ↓                      ↓
     PostgreSQL           Knowledge Base


        \                      /
         └────── Result ─────┘
                   ↓
              Agent observes
                   ↓
           Another action?
              /          \
           Yes            No
            ↓               ↓
        Another Tool    Final Response



12. RAG & Knowledge Architecture
     Policy / FAQ Documents
             ↓
     Document Loader
             ↓
     Text Extraction
             ↓
     Chunking
             ↓
     Embedding Model
             ↓
     PostgreSQL + pgvector
             ↓
     Semantic Search
             ↓
     Relevant Chunks
             ↓
     LLM
             ↓
     Grounded Answer

Suggested knowledge documents:

●   event_policy.pdf
●   registration_policy.pdf
●   cancellation_policy.pdf
●   venue_policy.pdf
●   attendance_policy.pdf
●   faq.pdf



13. Business Tool vs RAG Routing
User Request                        Route                          Example Tool
Transactional request               Business tools                 register_participant()
Event discovery                     Business tools                 search_events()
Venue availability                  Business tools                 check_venue_availability()
Policy/FAQ question                 RAG                            search_event_policy()
Hybrid request                      Multiple tools + RAG           search → policy → registration





14. Frontend Requirements
●   /login – authentication
●   /register – account creation
●   /dashboard – overview and statistics
●   /events – event search/filter/list
●   /events/[id] – event details
●   /venues – venue information
●   /registrations – participant registrations
●   /ai-assistant – natural-language assistant
●   /admin/users – user management
●   /admin/agent-activity – agent observability



15. Logging & Observability
●   Request ID / Agent run ID
●   User ID
●   Timestamp
●   User request
●   Detected intent
●   Tool selected
●   Tool input
●   Tool output
●   Latency
●   Errors
●   Final response

     Agent Run
     -------------------------
     Run ID: abc123
     User: 101
     Request: Find AI workshop
     Intent: SEARCH_EVENT
     Tool: search_events()
     Latency: 120ms
     Result: 3 events found
     Final: 3 AI workshops available...



16. Non-Functional Requirements
Security
●   Password hashing
●   JWT
●   RBAC
●   Input validation
●   Authorization checks

Reliability
● Exception handling

● Tool failure handling
● Retry handling
● Database transaction management

Performance
● API latency tracking
● Database indexing
● Efficient vector retrieval

Maintainability
●   Clean architecture
●   Service layer
●   Separation of agent/tools/business logic
●   Environment-based configuration

Testing
●   Unit tests
●   Integration tests
●   API tests
●   Agent tests
●   RAG tests
●   End-to-end tests



17. Eight-Week Implementation Roadmap
Week 1 – Requirements & Architecture
●   Understand event-management domain, users, roles, and use cases.
●   Understand Agentic AI versus a normal chatbot.
●   Define functional and non-functional requirements.
●   Design system architecture, database ER diagram, APIs, and agent workflow.
●   Deliverables: requirements, architecture, database design, API design.

Week 2 – Backend Foundation
●   Set up Python, uv, FastAPI, PostgreSQL, SQLAlchemy, and Alembic.
●   Implement authentication and role management.
●   Implement user, venue, and event CRUD APIs.
●   Implement registration APIs and validation.
●   Deliverable: working non-AI event-management backend.

Week 3 – Agent Foundation
●   Integrate an LLM.
●   Learn structured output and tool calling.
●   Create LangGraph state, nodes, and edges.
●   Implement search_events(), create_event(), and get_event_details().

Week 4 – Event Operations Agent
● Add registration and cancellation tools.


● Add venue availability.
● Add event update/cancel tools.
● Implement and test multi-step agent workflows.

Week 5 – Event Knowledge RAG
●   Prepare event, registration, cancellation, venue, and attendance policies.
●   Implement document loading and chunking.
●   Generate embeddings.
●   Store vectors in pgvector.
●   Implement semantic retrieval.

Week 6 – Agent + RAG
●   Expose policy retrieval as an agent tool.
●   Route transactional requests to business tools.
●   Route knowledge questions to RAG.
●   Test combined tool + RAG workflows.

Week 7 – Frontend & Observability
●   Build login and dashboard.
●   Build event and registration pages.
●   Build AI chat interface.
●   Track agent requests, tool calls, results, latency, and errors.

Week 8 – Testing & Deployment
●   Perform unit, integration, agent, RAG, API, and end-to-end testing.
●   Improve error handling and reliability.
●   Containerize with Docker.
●   Deploy the complete application.



18. Recommended Development Sequence
1. Understand requirements and use cases.

2. Design database and architecture.

3. Build normal FastAPI backend and PostgreSQL operations.

4. Implement authentication and role-based access.

5. Expose business operations as controlled tools.

6. Build the LangGraph agent.

7. Connect the agent to event-management tools.

8. Build and test the RAG pipeline.

9. Connect RAG to the agent.

10. Build frontend dashboard and AI chat.


11. Add observability and testing.

12. Deploy the complete system.



19. MVP Scope
The MVP should prove one complete natural-language event-management workflow.

     Login → AI Chat → Search Event → Check Availability → Register → Confirmation

MVP features:

●   Create event
●   View/search events
●   Register for an event
●   Cancel registration
●   Check venue availability
●   AI event assistant
●   Basic authentication
●   Basic policy RAG



20. Final Demonstration Scenario
1. User logs into the application.

2. User asks: “Find an AI workshop this weekend.”

3. Agent calls the event search tool.

4. User asks: “Register me for the available workshop.”

5. Agent checks availability and calls the registration tool.

6. User asks: “What is the cancellation policy?”

7. Agent calls the RAG/policy tool and returns the relevant answer.

8. Dashboard shows the event, registration, and agent activity.



21. Example Multi-Step Agent Workflow
     User:
     "Find an AI workshop this weekend and register me."
     
     Step 1 → Understand request
     Step 2 → search_events()
     Step 3 → Identify matching event
     Step 4 → check_venue_availability()
     Step 5 → register_participant()
     Step 6 → Observe tool result
     Step 7 → Return confirmation




22. MVP vs Future Enhancements
MVP                                               Future Enhancements
Event CRUD                                        Event recommendations
Registration                                      Automated notifications
Venue availability                                Calendar/external integrations
Single agent                                      Multi-agent workflows
Basic RAG                                         Advanced event knowledge assistant
AI chat                                           Voice-based event assistant
Basic dashboard                                   Advanced analytics and reporting



23. Project Learning Path for Interns
   Python
     ↓
   OOP
     ↓
   FastAPI
     ↓
   REST APIs
     ↓
   PostgreSQL
     ↓
   SQLAlchemy
     ↓
   Authentication
     ↓
   LLM
     ↓
   Prompt Engineering
     ↓
   Structured Output
     ↓
   Tool Calling
     ↓
   LangGraph
     ↓
   Agent State
     ↓
   Multi-step Agents
     ↓
   Embeddings
     ↓
   Vector Database
     ↓
   RAG
     ↓
   Agent + RAG
     ↓
   Frontend
     ↓
   Logging
     ↓
   Testing
     ↓
   Docker

       ↓
     Deployment



24. Definition of Done
●   Users can securely log in and receive role-appropriate access.
●   Admins can create, update, search, and cancel events.
●   Venues and availability are validated.
●   Users can register and cancel registrations.
●   AI agent can select and execute controlled tools.
●   Agent can complete at least one multi-step workflow.
●   RAG can answer event-policy questions from indexed documents.
●   Dashboard and AI chat are functional.
●   Agent runs, tool calls, errors, and latency are logged.
●   Unit, integration, agent, RAG, and E2E tests are implemented.
●   Application can be containerized and deployed.





```
