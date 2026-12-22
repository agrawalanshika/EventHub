from alembic import op

revision = "005"
down_revision = "004"


def upgrade():
    op.execute("""
    ALTER TABLE events ADD COLUMN category text NOT NULL DEFAULT 'Other';
    CREATE TABLE bookmarks(
      user_id uuid NOT NULL REFERENCES users(id),
      event_id uuid NOT NULL REFERENCES events(id),
      PRIMARY KEY(user_id,event_id)
    );
    """)


def downgrade():
    op.execute("DROP TABLE bookmarks; ALTER TABLE events DROP COLUMN category")
