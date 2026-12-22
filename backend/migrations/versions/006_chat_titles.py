from alembic import op

revision = "006"
down_revision = "005"


def upgrade():
    op.execute("""
    ALTER TABLE agent_sessions ADD COLUMN title text, ADD COLUMN deleted_at timestamptz;
    CREATE INDEX live_sessions ON agent_sessions(user_id,created_at) WHERE deleted_at IS NULL;
    """)


def downgrade():
    op.execute("""
    DROP INDEX live_sessions;
    ALTER TABLE agent_sessions DROP COLUMN deleted_at, DROP COLUMN title;
    """)
