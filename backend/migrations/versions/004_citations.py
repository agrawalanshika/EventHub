from alembic import op

revision = "004"
down_revision = "003"


def upgrade():
    op.execute(
        "ALTER TABLE agent_runs ADD COLUMN citations jsonb NOT NULL DEFAULT '[]'::jsonb"
    )


def downgrade():
    op.drop_column("agent_runs", "citations")
