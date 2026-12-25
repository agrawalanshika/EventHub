from concurrent.futures import ThreadPoolExecutor
from time import monotonic

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.agent import provider
from app.agent.commands import smalltalk
from app.agent.policy import route
from app.agent.state import AgentState, Plan
from app.core.config import zone
from app.models import Venue
from app.models.chat import Call
from app.tools.event_tools import Clarify, execute
from app.tools.lookup_tools import resolve_event
from app.tools.rag_tools import FEE_QUESTION, search_event_policy

MAX_CALLS = 8
CLARIFY = (
    "I can help with EventHub events. Try:\n"
    "• Find robotics events\n"
    "• Find an AI workshop this weekend\n"
    "• Tell me more about the first one\n"
    "• Check availability / Register me for 2 / Cancel my registration for 2\n"
    "• What is the cancellation policy?\n"
    "You can also see your bookings on the Registrations page."
)
pool = ThreadPoolExecutor(max_workers=4)


class Nodes:
    def __init__(self, db, actor, run, context, deadline):
        self.signup = False
        self.conditional = False
        self.checked = False
        self.after_policy = None
        self.policy_text = ""
        self.next_plan = None
        self.db, self.actor, self.run, self.context, self.deadline = (
            db,
            actor,
            run,
            context,
            deadline,
        )

    def remaining(self):
        remaining = self.deadline - monotonic()
        if remaining <= 0:
            raise HTTPException(504, "Turn timed out.")
        return remaining

    def plan(self, state: AgentState):
        if len(state["tool_calls"]) >= MAX_CALLS:
            raise HTTPException(409, "Tool limit reached.")
        proposal = self.next_plan
        from_model = False
        chat = None if state["repeat"] else smalltalk(state["message"])
        if chat:
            self.run.intent = "small_talk"
            return {"intent": "small_talk", "final_response": chat}
        if not state["repeat"]:
            proposal, self.signup, self.conditional = route(
                state["message"], self.context
            )
        if proposal is None:
            future = pool.submit(
                provider.propose,
                state["message"],
                {"results": self.context.get("titles", [])},
                self.remaining(),
            )
            try:
                proposal = future.result(timeout=self.remaining())
            except TimeoutError:
                future.cancel()
                raise HTTPException(504, "Turn timed out.") from None
            from_model = True
            if proposal.tool in {"register_participant", "cancel_registration"}:
                proposal = Plan(tool="clarify")
            if proposal.tool == "search_event_policy":
                proposal = Plan(
                    tool="search_event_policy", arguments={"question": state["message"]}
                )
        name = proposal.arguments.get("event_name")
        if name is not None:
            scope = {
                "cancel_registration": "mine",
                "register_participant": "open",
                "check_venue_availability": "open" if self.signup else "any",
            }.get(proposal.tool, "any")
            try:
                key = resolve_event(self.db, self.actor, str(name), scope, self.context)
            except Clarify as exc:
                self.run.status = "clarification"
                self.run.intent = proposal.tool
                return {"intent": "clarify", "final_response": str(exc)}
            arguments = {
                k: v for k, v in proposal.arguments.items() if k != "event_name"
            }
            if proposal.tool == "get_event_details":
                self.context["ids"] = [
                    key
                ]  # server-resolved, so the ID guard accepts it
            else:
                arguments["event_id"] = key
            proposal = Plan(tool=proposal.tool, arguments=arguments)
        if (
            self.conditional
            and proposal.tool == "check_venue_availability"
            and not self.checked
        ):
            self.after_policy = proposal
            proposal = Plan(
                tool="search_event_policy", arguments={"question": FEE_QUESTION}
            )
        self.remaining()
        self.run.intent = "register_participant" if self.signup else proposal.tool
        if proposal.tool == "clarify":
            self.run.status = "clarification"
            return {
                "intent": "clarify",
                "final_response": (
                    self.reply(state, {"kind": "chat"}) if from_model else None
                )
                or CLARIFY,
            }
        return {"intent": proposal.tool, "tool_calls": [*state["tool_calls"], proposal]}

    def reply(self, state, facts):
        """Natural-language wording of verified facts; None keeps the fixed text."""
        try:
            timeout = min(self.remaining(), 12)
        except HTTPException:
            return None
        return provider.compose(
            state["message"], facts, self.context.get("history", []), timeout
        )

    def facts(self, state, result):
        args = state["tool_calls"][-1].arguments
        detail = state["intent"] == "get_event_details"
        venues = {
            v.id: v
            for v in (
                self.db.get(Venue, key) for key in {e.venue_id for e in result.events}
            )
            if v
        }

        def where(e):
            v = venues.get(e.venue_id)
            return (
                {
                    "venue": v.name,
                    "venue_location": v.location,
                    "venue_capacity": v.capacity,
                }
                if v
                else {}
            )

        return {
            "kind": state["intent"],
            "search": {
                k: v
                for k, v in args.items()
                if k in {"q", "date", "date_to", "weekend", "venue", "category"}
            },
            "listing": result.text[:1500],
            "events": [
                {
                    "number": i,
                    "title": e.title,
                    "category": e.category,
                    **where(e),
                    "ends": str(e.ends_at.astimezone(zone).time()),
                    "date": str(e.date),
                    "time": str(e.time),
                    "timezone": e.timezone,
                    "status": e.status,
                    "seats_left": e.remaining,
                    **(
                        {
                            "description": (e.description or "")[:400],
                            "capacity": e.capacity,
                        }
                        if detail
                        else {}
                    ),
                }
                for i, e in enumerate(result.events, 1)
            ],
        }

    def act(self, state: AgentState):
        self.remaining()
        plan = state["tool_calls"][-1]
        call = Call(
            run_id=self.run.id,
            position=len(state["tool_calls"]),
            tool=plan.tool,
            input=plan.arguments,
        )
        self.db.add(call)
        self.db.flush()
        started = monotonic()
        try:
            with self.db.begin_nested():
                self.db.refresh(self.actor)
                if not self.actor.active:
                    raise HTTPException(403, "Account disabled.")
                if plan.tool == "search_event_policy":
                    result = search_event_policy(
                        self.db, plan.arguments, conditional=self.conditional
                    )
                else:
                    if plan.tool == "register_participant" and (
                        not self.signup or (self.conditional and not self.checked)
                    ):
                        raise HTTPException(409, "Registration requirements not met.")
                    result = execute(
                        self.db, self.actor, plan, state["message"], self.context
                    )
                self.remaining()
            call.output = result.model_dump(mode="json")
            return {"tool_results": [*state["tool_results"], result]}
        except Clarify as exc:
            self.run.status = "clarification"
            call.output = {"clarification": str(exc)}
            return {"final_response": str(exc)}
        except HTTPException as exc:
            call.error = str(exc.detail)
            raise
        except IntegrityError:
            call.error = "Conflicting booking"
            raise HTTPException(409, call.error) from None
        except Exception:
            call.error = "Tool execution failed"
            raise
        finally:
            call.latency_ms = int((monotonic() - started) * 1000)

    def observe(self, state: AgentState):
        if state["final_response"]:
            return {"repeat": False}
        result = state["tool_results"][-1]
        if state["intent"] == "search_event_policy":
            self.run.citations = result.citations
            documents = (
                [{"text": result.text, "citations": result.citations}]
                if result.citations
                else []
            )
            if not self.conditional:
                text = result.text
                marks = [f"[{c['filename']}, p. {c['page']}]" for c in result.citations]
                worded = (
                    self.reply(
                        state, {"kind": "policy", "answer": text, "citations": marks}
                    )
                    if result.citations
                    else None
                )
                if worded and all(m in worded for m in marks):
                    text = worded
                return {
                    "repeat": False,
                    "final_response": text,
                    "retrieved_documents": documents,
                }
            if result.condition != "allowed":
                reason = (
                    "Cancellation is not free."
                    if result.condition == "disallowed"
                    else "I couldn't verify free cancellation under the selected policy."
                )
                refs = " ".join(
                    f"[{c['filename']}, p. {c['page']}]" for c in result.citations
                )
                return {
                    "repeat": False,
                    "final_response": f"{reason} No registration was made. {refs}".strip(),
                    "retrieved_documents": documents,
                }
            self.checked = True
            self.policy_text = result.text
            self.next_plan = self.after_policy
            return {"repeat": True, "retrieved_documents": documents}
        if state["intent"] == "search_events" or result.events:
            if state["intent"] == "search_events":
                self.context["require_free"] = self.conditional
            elif state["intent"] == "register_participant":
                self.context.pop("require_free", None)
            self.context.update(
                ids=[str(e.id) for e in result.events],
                titles=[e.title[:100] for e in result.events],
            )
        if self.signup and state["intent"] == "search_events":
            if len(result.events) > 1:
                self.run.status = "clarification"
                return {
                    "repeat": False,
                    "final_response": result.text
                    + "\nWhich event? Reply 'Register me for 1' with your chosen number.",
                }
            if result.events:
                self.next_plan = Plan(
                    tool="check_venue_availability",
                    arguments={"event_id": str(result.events[0].id)},
                )
                return {"repeat": True}
        if (
            self.signup
            and state["intent"] == "check_venue_availability"
            and result.available
        ):
            self.next_plan = Plan(
                tool="register_participant",
                arguments={"event_id": str(result.events[0].id)},
            )
            return {"repeat": True}
        if (
            state["intent"] == "search_events"
            and len(result.events) == 1
            and "details" in state["message"].lower()
        ):
            self.next_plan = Plan(tool="get_event_details", arguments={"position": 1})
            return {"repeat": True}
        final = result.text
        if self.policy_text:
            final += "\n" + self.policy_text
        elif state["intent"] in {
            "search_events",
            "get_event_details",
            "search_venues",
            "my_registrations",
            "check_venue_availability",
        }:
            final = self.reply(state, self.facts(state, result)) or final
        return {"repeat": False, "final_response": final}
