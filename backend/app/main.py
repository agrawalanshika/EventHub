import logging

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, OperationalError
from starlette.exceptions import HTTPException

from app.api import (
    admin,
    auth,
    chat,
    discover,
    events,
    registrations,
    users,
    venues,
)
from app.core.logging import observe
from app.core.security import DB

app = FastAPI(title="EventHub", version="0.7.0")
app.middleware("http")(observe)
for module in (discover, auth, users, venues, events, registrations, chat, admin):
    app.include_router(module.router, prefix="/api")


def error(request, status, message):
    return JSONResponse(
        status_code=status,
        content={
            "code": str(status),
            "message": message,
            "request_id": str(request.state.request_id),
        },
    )


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return error(request, exc.status_code, exc.detail)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return error(
        request,
        422,
        "Invalid " + ", ".join(".".join(map(str, x["loc"])) for x in exc.errors()),
    )


@app.exception_handler(IntegrityError)
async def conflict(request, exc):
    return error(request, 409, "Duplicate record or conflicting booking")


@app.exception_handler(OperationalError)
async def offline(request, exc):
    return error(request, 503, "Database temporarily unavailable")


@app.exception_handler(Exception)
async def unexpected(request, exc):
    logging.getLogger("uvicorn.error").error(
        "Unhandled error on %s %s", request.method, request.url.path, exc_info=exc
    )
    return error(request, 500, "Internal server error")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready(db: DB):
    db.execute(text("select 1 from users limit 1"))
    return {"status": "ready"}
