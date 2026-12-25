"""Commands with server-verified targets. A model proposal alone cannot reserve a seat."""

import re

from app.agent.state import Plan

ID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
TARGET = rf"(?:{ID}|#?[1-9]\d?|the (?:first|second|third) one|it|the available workshop|this event)"


MINE = (
    r"(?:(?:show|list|view|see|get)(?: me)? )?my "
    r"(?:regist\w*|bookings?|seats|tickets|events|sign-?ups)(?: list)?"
    r"|what (?:events |seats )?(?:am i|have i) (?:registered|signed up|booked)(?: for| in| to)?"
    r"|what(?:'s| is) my (?:registration|booking) status"
)
NAMED = [
    (
        r"(?:cancel (?:my )?regist\w*|unregister me|cancel my (?:seat|booking|ticket))"
        + r"(?: (?:for|from|of|to))? (?:the )?(?:event )?(.+)",
        "cancel_registration",
    ),
    (
        (
            r"(?:cancel|remove|delete) (?:my |the |your )?(?:registration|booking|seat|ticket)s? "
            r"(?:for|to|of|from) (?:the )?(?:event )?(.+)"
        ),
        "cancel_registration",
    ),
    (
        (
            r"(?:cancel|remove|delete|undo) (?:my |the )?(?!regist|booking|seat|ticket)(.+?) "
            r"(?:regist\w*|booking|reservation|seat|ticket)"
        ),
        "cancel_registration",
    ),
    (
        r"unregister(?: me)?(?: (?:from|for))? (?:the )?(?:event )?(.+)",
        "cancel_registration",
    ),
    (
        r"(?:register me|sign me up|book me)(?: (?:for|to|in|into|at))? (?:the )?(?:event )?(.+)",
        "register_participant",
    ),
    (
        r"(?:check )?availability (?:for|of) (?:the )?(?:event )?(.+)",
        "check_venue_availability",
    ),
]


def resolve(token, context):
    ids = context.get("ids", [])
    if token and re.fullmatch(ID, token):
        return token
    if token and token.startswith("the ") and token.endswith(" one"):
        token = str(["first", "second", "third"].index(token.split()[1]) + 1)
    if token and token.lstrip("#").isdigit():
        index = int(token.lstrip("#")) - 1
        return ids[index] if 0 <= index < len(ids) else None
    return ids[0] if len(ids) == 1 else None


def command(raw, context):
    message = raw.strip().lower().rstrip(".!?")
    message = re.sub(
        r"^(?:(?:hi|hey|hello),? )?(?:please |kindly )?"
        r"(?:(?:can|could|would|will) you (?:please )?|i (?:want|need|would like|'d like) (?:you )?to |"
        r"i'd like (?:you )?to |go ahead and )",
        "",
        message,
    )
    message = message.removeprefix("please ").removesuffix(" please").strip()
    if message == "confirm creation":
        return Plan(tool="create_event"), False
    if message == "confirm update":
        return Plan(tool="update_event"), False
    if message == "confirm event cancellation":
        return Plan(tool="cancel_event"), False
    match = re.fullmatch(
        r"find (?:an? )?([\w -]{1,80}?) this weekend( and register me)?", message
    )
    if match and not re.search(r"\b(if|unless|only|not|except|without)\b", message):
        return Plan(
            tool="search_events", arguments={"q": match[1], "weekend": True}
        ), bool(match[2])
    ask = re.fullmatch(
        r"(?:(?:tell me|let me know|show me|find me|find) )?(?:if )?"
        r"(?:(?:do you have|are there|is there|there (?:is|are)|have you got) )?"
        r"(?:any|some|an?) (?:upcoming |new )?([\w -]{2,40}?) events?",
        message,
    )
    if ask and not re.search(
        r"\b(if|unless|only|not|except|without|register|cancel)\b", ask[1]
    ):
        return Plan(tool="search_events", arguments={"q": ask[1]}), False
    for pattern, tool in [
        (
            rf"(?:register me|sign me up)(?: (?:for|to) (?:event )?({TARGET}))?",
            "register_participant",
        ),
        (
            rf"cancel (?:my )?regist\w*(?: for (?:event )?({TARGET}))?",
            "cancel_registration",
        ),
        (
            rf"check availability(?: for (?:event )?({TARGET}))?",
            "check_venue_availability",
        ),
        (rf"cancel event(?: ({TARGET}))?", "cancel_event"),
    ]:
        match = re.fullmatch(pattern, message)
        if match:
            key = resolve(match[1], context)
            if not key:
                return Plan(tool="clarify"), False
            return Plan.model_validate(
                {
                    "tool": "check_venue_availability"
                    if tool == "register_participant"
                    else tool,
                    "arguments": {"event_id": key},
                }
            ), tool == "register_participant"
    if re.fullmatch(MINE, message):
        return Plan(tool="my_registrations"), False
    if not re.search(r"\b(if|unless|only|not|except|without)\b", message):
        for pattern, tool in NAMED:
            match = re.fullmatch(pattern, message)
            if match and len(match[1]) <= 100:
                return Plan.model_validate(
                    {
                        "tool": "check_venue_availability"
                        if tool == "register_participant"
                        else tool,
                        "arguments": {"event_name": match[1]},
                    }
                ), tool == "register_participant"
    edit = re.fullmatch(
        rf"update event ({TARGET}) (?:set )?capacity (?:to )?([1-9]\d{{0,9}})", message
    )
    if edit:
        key = resolve(edit[1], context)
        if not key:
            return Plan(tool="clarify"), False
        return Plan(
            tool="update_event",
            arguments={"event_id": key, "changes": {"capacity": int(edit[2])}},
        ), False
    slot = re.fullmatch(rf"check venue ({ID}) from (\S+) to (\S+)", message)
    if slot:
        return Plan(
            tool="check_venue_availability",
            arguments={
                "venue_id": slot[1],
                "starts_at": slot[2].upper(),
                "ends_at": slot[3].upper(),
            },
        ), False
    if re.search(r"\b(register|sign me up)\b", message) and re.search(
        r"\b(if|unless|only|not|without)\b", message
    ):
        return Plan(tool="clarify"), False
    return None, False


_THANKS = re.compile(
    r"(?:ok(?:ay)?,? |great,? |awesome,? |perfect,? )?"
    r"(?:thank ?you|thanks|thank u|thx|ty|cheers)"
    r"(?: so much| a lot| very much| again| a ton)?(?: (?:eventhub|assistant|bot))?"
)
_ACK = re.compile(
    r"(?:ok(?:ay)?|great|awesome|perfect|cool|nice|got it|alright|sounds good)"
)
_BYE = re.compile(
    r"(?:ok(?:ay)?,? )?(?:bye|goodbye|good ?night|see you(?: later| soon)?|cya)"
)
_HELLO = re.compile(
    r"(?:hi+|hello+|hey+|hola|good (?:morning|afternoon|evening))"
    r"(?: there| eventhub| assistant)?"
)


def smalltalk(raw):
    """Fixed replies for thanks, greetings and goodbyes, so no model call is needed."""
    message = re.sub(r"[^\w\s,']", "", raw.strip().lower()).strip()
    if _THANKS.fullmatch(message):
        return "You're welcome! Let me know if you'd like to find another event or check anything else."
    if _ACK.fullmatch(message):
        return "Glad to help! Just ask if you want to find or book another event."
    if _BYE.fullmatch(message):
        return "Goodbye! Enjoy your events."
    if _HELLO.fullmatch(message):
        return (
            "Hello! I can help you find events, check seats, register or cancel a "
            "booking, and answer questions about event policies. What would you like to do?"
        )
    return None
