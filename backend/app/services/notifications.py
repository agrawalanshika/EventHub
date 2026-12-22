"""Internal, post-commit domain events. No external delivery."""

from dataclasses import dataclass
from logging import getLogger
from uuid import UUID

from sqlalchemy import event
from sqlalchemy.orm import Session


@dataclass(frozen=True)
class Change:
    kind: str
    target_id: UUID


def enqueue(db, kind, target_id):
    transaction = db.get_nested_transaction() or db.get_transaction()
    db.info.setdefault("changes", []).append((transaction, Change(kind, target_id)))


@event.listens_for(Session, "after_soft_rollback")
def discard(db, transaction):
    def belongs(tx):
        while tx:
            if tx is transaction:
                return True
            tx = tx.parent
        return False

    db.info["changes"] = [
        item for item in db.info.get("changes", []) if not belongs(item[0])
    ]


def publish(change: Change):
    getLogger(__name__).info("Committed %s for %s", change.kind, change.target_id)


@event.listens_for(Session, "after_commit")
def dispatch(db):
    if db.in_nested_transaction():
        return
    for _, change in db.info.pop("changes", []):
        try:
            publish(change)
        except Exception:  # noqa: BLE001 - delivery must never invalidate a committed transaction
            getLogger(__name__).error("Notification hook failed for %s", change.kind)
