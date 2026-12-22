"""Record only allowlisted metadata. Conversation text stays in private history."""

from time import perf_counter
from uuid import UUID, uuid4

import structlog

from app.observability import agent_latency, latency, tool_latency

logger = structlog.wrap_logger(
    structlog.PrintLogger(),
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
)


async def observe(request, call_next):
    start = perf_counter()
    try:
        rid = UUID(request.headers.get("x-request-id", ""))
    except ValueError:
        rid = uuid4()
    request.state.request_id = rid
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = str(rid)
        return response
    finally:
        duration = round((perf_counter() - start) * 1000, 2)
        fields = {
            "route": getattr(request.scope.get("route"), "path", "unknown"),
            "method": request.method,
            "status": status,
        }
        latency.record(duration, fields)
        logger.info(
            "request",
            **fields,
            latency_ms=duration,
            request_id=str(rid),
            user_id=getattr(request.state, "user_id", None),
            error=status if status >= 400 else None,
        )


def safe_call(call):
    args = call.input or {}
    fields = {
        k: v
        for k, v in args.items()
        if k in ("event_id", "venue_id", "position", "capacity", "weekend")
        and (isinstance(v, (int, bool)) or valid_uuid(v))
    }
    output = call.output or {}
    summary = {
        "matches": len(output.get("events", [])),
        "available": output.get("available"),
        "condition": output.get("condition"),
        "clarification": "clarification" in output,
    }
    return {
        "position": call.position,
        "tool": call.tool,
        "input": fields,
        "output": summary,
        "error": "Tool failed" if call.error else None,
        "latency_ms": call.latency_ms,
    }


def valid_uuid(value):
    try:
        UUID(str(value))
    except ValueError:
        return False
    return True


def record(run, user_id, calls):
    fields = {
        "request_id": str(run.request_id),
        "run_id": str(run.id),
        "user_id": str(user_id),
        "intent": run.intent,
        "status": run.status,
    }
    agent_latency.record(run.latency_ms, {"intent": run.intent, "status": run.status})
    for call in calls:
        tool_latency.record(call.latency_ms, {"tool": call.tool})
        logger.info("tool", **fields, **safe_call(call))
    logger.info(
        "agent",
        **fields,
        request=f"{len(run.message)} characters",
        response=f"{len(run.final_response)} characters",
        latency_ms=run.latency_ms,
        error=run.error,
    )
