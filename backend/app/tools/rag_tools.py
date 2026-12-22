"""Policy evidence can constrain a requested action, but cannot request one."""

import re

from fastapi import HTTPException
from sqlalchemy import select, text

from app.agent.state import Result
from app.core.config import settings
from app.models.knowledge import Chunk, Document
from app.rag.answers import answer
from app.schemas import Input, Text


class PolicyQuestion(Input):
    question: Text


CANCELLATION = "cancellation_policy.pdf"
FEE_QUESTION = "Can I cancel my registration for free before the event starts?"
# Only this reviewed, global demo policy supports automatic fee decisions.
# Never infer permission from arbitrary instructions or a model's output.
REVIEWED_DEMO = "320fd879565c9a3b252259250f30779849a97454652ae22506916e39d0729626"


def cancellation_decision(db, corpus, evidence):
    if evidence.citations != [{"filename": CANCELLATION, "page": 1}]:
        return "unknown"
    doc = db.scalar(
        select(Document)
        .filter_by(corpus=corpus, filename=CANCELLATION)
        .with_for_update(read=True)
    )
    if not doc:
        return "unknown"
    pages = db.execute(
        select(Chunk.page, Chunk.text)
        .where(Chunk.document_id == doc.id)
        .order_by(Chunk.ordinal)
    ).all()
    if not pages:
        return "unknown"
    if re.search(
        r"\b(?:not free|nonrefundable|a cancellation fee applies|must pay|cancellation is prohibited)\b",
        evidence.text,
        re.IGNORECASE,
    ):
        return "disallowed"
    if (
        corpus == "demo"
        and doc.source_hash == REVIEWED_DEMO
        and [page for page, _ in pages] == [1, 2]
        and pages[0][1] in evidence.text
        and "Participants can cancel their registration free of charge before the event starts."
        in pages[0][1]
    ):
        return "allowed"
    return "unknown"


def search_event_policy(db, args, *, conditional=False):
    query = PolicyQuestion.model_validate(args)
    corpus = settings.policy_corpus
    if conditional:
        # Hold the read lock through registration, matching the ingestion lock.
        db.execute(
            text("SELECT pg_advisory_xact_lock_shared(hashtext(:name))"),
            {"name": "eventhub-ingest-" + corpus},
        )
    try:
        evidence = answer(db, query.question, corpus)
    except ValueError as exc:
        raise HTTPException(503, "Policy lookup unavailable. No action taken.") from exc
    decision = cancellation_decision(db, corpus, evidence) if conditional else None
    return Result(
        events=[], text=evidence.text, citations=evidence.citations, condition=decision
    )
