from alembic import op

revision = "001"
down_revision = None


def upgrade():
    op.execute("""
    CREATE EXTENSION IF NOT EXISTS btree_gist;
    CREATE TABLE users (
      id uuid PRIMARY KEY, name text NOT NULL, email text NOT NULL UNIQUE CHECK(email=lower(trim(email))),
      password_hash text NOT NULL, role text NOT NULL CHECK(role IN ('ADMIN','USER')), active boolean NOT NULL
    );
    CREATE TABLE venues (
      id uuid PRIMARY KEY, name text NOT NULL, location text NOT NULL,
      capacity integer NOT NULL CHECK(capacity>0), active boolean NOT NULL
    );
    CREATE TABLE events (
      id uuid PRIMARY KEY, title text NOT NULL, description text NOT NULL,
      venue_id uuid NOT NULL REFERENCES venues, created_by uuid NOT NULL REFERENCES users,
      starts_at timestamptz NOT NULL, ends_at timestamptz NOT NULL CHECK(ends_at>starts_at),
      timezone text NOT NULL, capacity integer NOT NULL CHECK(capacity>0),
      status text NOT NULL CHECK(status IN ('SCHEDULED','CANCELLED')),
      EXCLUDE USING gist (venue_id WITH =, tstzrange(starts_at,ends_at,'[)') WITH &&)
        WHERE (status='SCHEDULED')
    );
    CREATE INDEX event_start ON events(starts_at);
    CREATE INDEX venue_events ON events(venue_id,ends_at);
    CREATE TABLE registrations (
      id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users, event_id uuid NOT NULL REFERENCES events,
      registered_at timestamptz NOT NULL, status text NOT NULL CHECK(status IN ('CONFIRMED','CANCELLED','EVENT_CANCELLED'))
    );
    CREATE UNIQUE INDEX one_seat ON registrations(event_id,user_id) WHERE status='CONFIRMED';
    CREATE INDEX user_history ON registrations(user_id,registered_at);
    CREATE INDEX event_history ON registrations(event_id);
    CREATE TABLE audit_logs (
      id uuid PRIMARY KEY, actor_id uuid NOT NULL REFERENCES users, action text NOT NULL,
      target_id uuid NOT NULL, timestamp timestamptz NOT NULL, summary text NOT NULL
    );
    CREATE INDEX audit_actor ON audit_logs(actor_id,timestamp);
    """)


def downgrade():
    raise RuntimeError("Restore a reviewed backup to remove the initial schema")
