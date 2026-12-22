import re

from app.agent.commands import command
from app.agent.state import Plan

CONDITION = re.compile(
    r"^(.+?)\s+(?:only\s+)?if\s+cancellation\s+is\s+free[.!]?$", re.IGNORECASE
)
POLICY = re.compile(
    r"\b(polic(?:y|ies)|faq|rules?|requirements?|cancellation|fees?|attendance|check[ -]?in|late arrivals?|change my email|find my bookings|reserve per workshop|overlapping room bookings|who can create an event|cancel for free|cancel my registration for free)\b",
    re.IGNORECASE,
)


def route(message, context):
    if re.fullmatch(
        r"(?:how many seats are left|are there seats left|is it available)\??",
        message,
        re.IGNORECASE,
    ):
        message = "check availability"
    if re.fullmatch(
        r"can i cancel (?:it|my seat|my booking) for free\??", message, re.IGNORECASE
    ):
        message = "Can I cancel my registration for free?"
    match = CONDITION.fullmatch(message.strip())
    if match:
        plan, signup = command(match[1], context)
        if not signup:
            return Plan(tool="clarify"), False, False
        return plan, True, True
    plan, signup = command(message, context)
    if plan is not None:
        return (
            plan,
            signup,
            bool(
                signup
                and plan.tool == "check_venue_availability"
                and context.get("require_free")
            ),
        )
    if POLICY.search(message):
        return (
            Plan(tool="search_event_policy", arguments={"question": message}),
            False,
            False,
        )
    return None, False, False
