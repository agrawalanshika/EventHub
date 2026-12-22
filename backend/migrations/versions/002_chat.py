from alembic import op

revision = "002"
down_revision = "001"


def upgrade():
    op.execute("""
    CREATE TABLE agent_sessions (
      id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users,
      created_at timestamptz NOT NULL, context jsonb NOT NULL
    );
    CREATE INDEX owner_sessions ON agent_sessions(user_id,created_at);
    CREATE TABLE agent_runs (
      id uuid PRIMARY KEY, session_id uuid NOT NULL REFERENCES agent_sessions,
      started_at timestamptz NOT NULL, request_id uuid NOT NULL, message text NOT NULL,
      intent text NOT NULL, status text NOT NULL CHECK(status IN ('running','completed','clarification','failed')),
      final_response text NOT NULL, latency_ms integer NOT NULL, error text,
      UNIQUE(session_id,request_id)
    );
    CREATE INDEX session_history ON agent_runs(session_id,started_at);
    CREATE TABLE tool_calls (
      id uuid PRIMARY KEY, run_id uuid NOT NULL REFERENCES agent_runs,
      position integer NOT NULL CHECK(position>0), tool text NOT NULL, input jsonb NOT NULL,
      output jsonb NOT NULL, error text, latency_ms integer NOT NULL, UNIQUE(run_id,position)
    );
    """)


def downgrade():
    op.execute("DROP TABLE tool_calls,agent_runs,agent_sessions")
