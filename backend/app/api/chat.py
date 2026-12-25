import logging
import re
from time import monotonic
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import StringConstraints
from sqlalchemy import func, literal_column, select, text
from sqlalchemy.dialects.postgresql import aggregate_order_by

from app.agent.graph import invoke
from app.agent.nodes import Nodes
from app.agent.state import Answer, Question
from app.core.logging import record, safe_call
from app.core.security import DB, Actor, require_admin
from app.guardrails import WITHHELD, check_input, safe_output
from app.models import User
from app.models.chat import Call, Run, Thread
from app.schemas import Input
from app.services import now

router = APIRouter()
TURN_SECONDS = 30


def preview(message: str) -> str:
    """Short admin-facing request preview with contact and card details masked."""
    text_ = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[EMAIL]", message)
    text_ = re.sub(r"\b(?:\d[ -]?){13,19}\b", "[CARD]", text_)
    text_ = re.sub(r"\+?\d[\d ()-]{8,}\d", "[PHONE]", text_)
    text_ = " ".join(text_.split())
    return text_[:80] + ("…" if len(text_) > 80 else "")


def activity():
    tools = (
        select(
            func.string_agg(
                Call.tool, aggregate_order_by(literal_column("','"), Call.position)
            )
        )
        .where(Call.run_id == Run.id)
        .scalar_subquery()
    )
    return (
        select(
            Run.id,
            Thread.user_id,
            User.name.label("user_name"),
            Run.intent,
            Run.status,
            Run.request_id,
            Run.started_at,
            Run.latency_ms,
            Run.error,
            Run.message,
            tools.label("tool_names"),
        )
        .join(Thread, Run.session_id == Thread.id)
        .join(User, User.id == Thread.user_id)
    )


def listed(row, show_request=False):
    item = dict(row)
    message = item.pop("message", "") or ""
    if show_request:
        item["preview"] = preview(message)
    names = item.pop("tool_names", None)
    item["tool_names"] = names.split(",") if names else []
    return item


@router.get("/agent-runs")
def recent_runs(actor: Actor, db: DB):
    require_admin(actor)
    rows = db.execute(activity().order_by(Run.started_at.desc()).limit(200)).mappings()
    return [listed(r, show_request=True) for r in rows]


@router.get("/agent-runs/{id}")
def run_summary(id: UUID, actor: Actor, db: DB):
    require_admin(actor)
    summary = db.execute(activity().where(Run.id == id)).mappings().one_or_none()
    if summary is None:
        raise HTTPException(404, "Run not found.")
    return listed(summary)


def owned(db, user_id, key, lock=False):
    query = select(Thread).filter_by(id=key, user_id=user_id, deleted_at=None)
    thread = db.scalar(query.with_for_update() if lock else query)
    if thread is None:
        raise HTTPException(404, "Session not found.")
    return thread


def answer(run, *, replay=False):
    if replay and not safe_output(run.final_response, run.citations):
        raise HTTPException(422, WITHHELD)
    out = Answer(
        session_id=run.session_id,
        run_id=run.id,
        request_id=run.request_id,
        final_response=run.final_response,
        citations=run.citations,
    )
    if run.status == "failed":
        return JSONResponse(
            status_code=int(run.error),
            content={
                **out.model_dump(mode="json"),
                "code": run.error,
                "message": run.final_response,
            },
            headers={"X-Request-ID": str(run.request_id)},
        )
    return out


@router.post("/chat", response_model=Answer)
def chat(
    question: Question,
    request: Request,
    actor: Actor,
    db: DB,
    response: Response,
    x_request_id: Annotated[UUID | None, Header()] = None,
):
    started = monotonic()
    request_id = x_request_id or request.state.request_id
    response.headers["X-Request-ID"] = str(request_id)
    check_input(question.message)
    db.execute(text("SET LOCAL lock_timeout='3s'"))
    if x_request_id and not question.session_id:
        db.execute(
            text("SELECT pg_advisory_xact_lock(hashtextextended(:key,0))"),
            {"key": f"{actor.id}:{request_id}"},
        )
        previous = db.scalar(
            select(Run)
            .join(Thread)
            .where(
                Thread.user_id == actor.id,
                Thread.deleted_at.is_(None),
                Run.request_id == request_id,
            )
        )
        if previous:
            if previous.message != question.message:
                raise HTTPException(409, "Request ID reused for another message.")
            return answer(previous, replay=True)
    if question.session_id:
        thread = owned(db, actor.id, question.session_id, True)
        prior = db.scalar(
            select(Run).filter_by(session_id=thread.id, request_id=request_id)
        )
        if prior:
            if prior.message != question.message:
                raise HTTPException(409, "Request ID reused for another message.")
            return answer(prior, replay=True)
    else:
        thread = Thread(user_id=actor.id, created_at=now())
        db.add(thread)
        db.flush()
    run = Run(
        session_id=thread.id,
        request_id=request_id,
        started_at=now(),
        message=question.message,
    )
    db.add(run)
    db.flush()
    context = dict(thread.context)
    if question.message.lower() not in {"confirm update", "confirm event cancellation"}:
        context.pop("change", None)
    if question.message.lower() != "confirm creation":
        context.pop("draft", None)
        thread.context = dict(context)
    try:
        result = invoke(Nodes(db, actor, run, context, started + TURN_SECONDS))
        candidate = result["final_response"]
        if run.status == "running":
            run.status = "completed"
        context["history"] = [
            *context.get("history", []),
            {
                "user": question.message[:300],
                # Model-only replies never become trusted history.
                "assistant": "(no action taken)"
                if run.status == "clarification"
                else candidate[:400],
            },
        ][-3:]
        thread.context = context
    except HTTPException as exc:
        run.status = "failed"
        run.error = str(exc.status_code)
        candidate = str(exc.detail)
    except Exception:
        logging.getLogger("uvicorn.error").exception("Agent run %s failed", run.id)
        run.status = "failed"
        run.error = "500"
        candidate = "The assistant could not complete this request."
    # Raise outside the agent handler so database() rolls back the entire turn.
    if not safe_output(candidate, run.citations):
        raise HTTPException(422, WITHHELD + " No changes were saved.")
    run.final_response = candidate
    run.latency_ms = int((monotonic() - started) * 1000)
    db.flush()
    record(run, actor.id, ordered_calls(db, run.id))
    return answer(run)


class Rename(Input):
    title: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)
    ]


@router.get("/chat/sessions")
def sessions(actor: Actor, db: DB):
    first = (
        select(Run.message)
        .where(Run.session_id == Thread.id)
        .order_by(Run.started_at)
        .limit(1)
        .scalar_subquery()
    )
    rows = db.execute(
        select(Thread.id, Thread.created_at, Thread.title, first)
        .where(Thread.user_id == actor.id, Thread.deleted_at.is_(None))
        .order_by(Thread.created_at.desc())
    )
    return [
        {
            "session_id": id,
            "created_at": created,
            "title": title or (preview or "")[:60] or None,
            "custom_title": title is not None,
        }
        for id, created, title, preview in rows
    ]


@router.patch("/chat/sessions/{id}")
def rename(id: UUID, body: Rename, actor: Actor, db: DB):
    thread = owned(db, actor.id, id, True)
    thread.title = body.title
    return {"session_id": thread.id, "title": thread.title}


@router.delete("/chat/sessions/{id}")
def remove(id: UUID, actor: Actor, db: DB):
    # Soft delete: the conversation disappears for its owner while admin traces stay.
    thread = owned(db, actor.id, id, True)
    thread.deleted_at = now()
    thread.context = {}
    return {"session_id": thread.id, "deleted": True}


@router.get("/chat/sessions/{id}")
def history(id: UUID, actor: Actor, db: DB):
    owned(db, actor.id, id)
    rows = db.scalars(select(Run).filter_by(session_id=id).order_by(Run.started_at))
    history_rows = []
    for r in rows:
        visible = safe_output(r.final_response, r.citations)
        history_rows.append(
            {
                "run_id": r.id,
                "request_id": r.request_id,
                "message": r.message,
                "final_response": r.final_response if visible else WITHHELD,
                "citations": r.citations if visible else [],
                "status": r.status,
                "started_at": r.started_at,
            }
        )
    return history_rows


def ordered_calls(db, key):
    return db.scalars(select(Call).filter_by(run_id=key).order_by(Call.position)).all()


@router.get("/agent-runs/{id}/trace")
def trace(id: UUID, actor: Actor, db: DB):
    summary = run_summary(id, actor, db)
    run = db.get(Run, id)
    if not run:
        raise HTTPException(404, "Run not found")
    return {
        **summary,
        "request": f"{run.intent} - {len(run.message)} characters",
        "response": f"{run.status} - {len(run.final_response)} characters",
        "citations": run.citations,
        "calls": [safe_call(c) for c in ordered_calls(db, id)],
    }
