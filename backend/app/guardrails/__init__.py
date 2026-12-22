"""Local, check-only NeMo rails for EventHub chat."""

from pathlib import Path

from fastapi import HTTPException
from nemoguardrails import Guardrails, RailsConfig
from nemoguardrails.rails.llm.options import RailStatus, RailType

from app.core.logging import logger

_engine = Guardrails(
    RailsConfig.from_path(str(Path(__file__).parent)), require_iorails=True
)
WITHHELD = "This response was withheld because it may contain sensitive information."


def _allowed(text: str, rail: RailType) -> bool:
    role = "user" if rail == RailType.INPUT else "assistant"
    try:
        result = _engine.check([{"role": role, "content": text}], rail_types=[rail])
    except Exception:  # noqa: BLE001 - fail closed without leaking NeMo payloads
        logger.error("chat_rail_unavailable", direction=rail.value)
        raise HTTPException(
            503, "Chat safety checks are unavailable. Please try again later."
        ) from None
    if result.status == RailStatus.PASSED:
        return True
    logger.info("chat_rail_blocked", direction=rail.value)
    return False


def check_input(message: str) -> None:
    if not _allowed(message, RailType.INPUT):
        raise HTTPException(
            422,
            "Please remove private details or instructions to bypass access rules and try again.",
        )


def safe_output(message: str, citations: list[dict]) -> bool:
    content = "\n".join([message, *(str(c.get("filename", "")) for c in citations)])
    return _allowed(content, RailType.OUTPUT)
