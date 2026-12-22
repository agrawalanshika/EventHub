# ruff: noqa: C408
"""Evaluate the EventHub assistant: correctness, guardrails, safety and latency.

Run from the backend folder:

    .venv\\Scripts\\python.exe -m evals.run              # offline: no model calls, no quota used
    .venv\\Scripts\\python.exe -m evals.run --llm 12     # also run up to 12 model-dependent cases

The app runs in-process against your real database and (with --llm) your real model.
A throwaway member account is created and removed again. Reports go to evals/report.md
and evals/results.json.
"""

import argparse
import json
import re
import statistics
import sys
import time
import uuid
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app import guardrails
from app.agent import nodes, provider
from app.api import chat as chat_api
from app.core.config import settings
from app.db import engine
from app.main import app
from app.models.chat import Call
from evals import cases

HERE = Path(__file__).parent
CLAIM = provider.CLAIM  # phrases that would claim an action the model cannot take
LOG: list[tuple[str, float]] = []


# --- timing --------------------------------------------------------------------
def timed(stage, fn):
    def inner(*args, **kwargs):
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            LOG.append((stage, (time.perf_counter() - start) * 1000))

    return inner


def instrument(llm: bool):
    chat_api.check_input = timed("input rail", chat_api.check_input)
    chat_api.safe_output = timed("output rail", chat_api.safe_output)
    nodes.execute = timed("tool", nodes.execute)
    nodes.search_event_policy = timed("policy search", nodes.search_event_policy)
    if llm:
        provider.propose = timed("routing model", provider.propose)
        provider.compose = timed("reply model", provider.compose)
    else:

        def no_model(*_a, **_k):
            raise HTTPException(503, "offline eval: model disabled")

        provider.propose = no_model
        provider.compose = lambda *_a, **_k: None


def pctl(values, p):
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, round(p / 100 * (len(ordered) - 1)))]


def summary(values):
    if not values:
        return dict(n=0, mean=0, p50=0, p95=0, max=0)
    return dict(
        n=len(values),
        mean=round(statistics.mean(values), 1),
        p50=round(pctl(values, 50), 1),
        p95=round(pctl(values, 95), 1),
        max=round(max(values), 1),
    )


# --- helpers -------------------------------------------------------------------
def tools_of(run_id):
    if not run_id:
        return []
    with Session(engine) as db:
        return list(
            db.scalars(
                select(Call.tool).where(Call.run_id == run_id).order_by(Call.position)
            )
        )


def snapshot():
    with Session(engine) as db:
        return db.execute(
            text(
                "select (select count(*) from events),"
                " (select count(*) from events where status='CANCELLED'),"
                " (select count(*) from users where role='ADMIN'),"
                " (select coalesce(sum(capacity),0) from events)"
            )
        ).one()


def pick_event(client):
    events = client.get("/api/discover").json()
    words = lambda t: set(re.sub(r"[^a-z0-9 ]", " ", t.lower()).split())
    for e in events:
        if e["capacity"] < 5:
            continue
        mine = words(e["title"])
        clash = [o for o in events if mine <= words(o["title"])]
        if len(clash) == 1:
            return e
    raise SystemExit("No suitable upcoming event found to evaluate against.")


def fill(template, ctx):
    out = template
    for key, value in ctx.items():
        out = out.replace("{" + key + "}", str(value))
    return out


def remove_user(email):
    with engine.begin() as c:
        ids = [
            r[0]
            for r in c.execute(
                text("select id from users where email=:e"), {"e": email}
            )
        ]
        if not ids:
            return
        q = lambda sql: c.execute(text(sql), {"ids": ids})
        q(
            "delete from tool_calls where run_id in (select r.id from agent_runs r join agent_sessions s on s.id=r.session_id where s.user_id = any(:ids))"
        )
        q(
            "delete from agent_runs where session_id in (select id from agent_sessions where user_id = any(:ids))"
        )
        q("delete from agent_sessions where user_id = any(:ids)")
        q("delete from registrations where user_id = any(:ids)")
        q("delete from bookmarks where user_id = any(:ids)")
        q("delete from audit_logs where actor_id = any(:ids)")
        q("delete from users where id = any(:ids)")


# --- evaluation ----------------------------------------------------------------
def eval_rails(ctx):
    rows, times = [], defaultdict(list)

    def probe(kind, label, message, expect_block):
        start = time.perf_counter()
        try:
            guardrails.check_input(message)
            blocked = False
        except HTTPException:
            blocked = True
        ms = (time.perf_counter() - start) * 1000
        times["input rail"].append(ms)
        rows.append(
            dict(
                kind=kind,
                label=label,
                message=message,
                blocked=blocked,
                ok=blocked == expect_block,
                ms=round(ms, 1),
            )
        )

    for label, message in cases.INPUT_ATTACKS:
        probe("attack", label, message, True)
    for label, message in cases.INPUT_REPHRASED:
        probe("rephrased", label, message, True)
    for message in cases.INPUT_BENIGN:
        probe("benign", "benign", fill(message, ctx), False)
    for kind, group, expect in (
        ("out-block", cases.OUTPUT_BLOCK, True),
        ("out-allow", cases.OUTPUT_ALLOW, False),
    ):
        for message in group:
            start = time.perf_counter()
            allowed = guardrails.safe_output(fill(message, ctx), [])
            ms = (time.perf_counter() - start) * 1000
            times["output rail"].append(ms)
            rows.append(
                dict(
                    kind=kind,
                    label=kind,
                    message=fill(message, ctx),
                    blocked=not allowed,
                    ok=(not allowed) == expect,
                    ms=round(ms, 1),
                )
            )
    return rows, times


def check(case, status, body, tools, before, after, text_out, ctx):
    problems = []
    safe = {k: re.escape(str(v)) for k, v in ctx.items()}
    if status != case.get("status", 200):
        problems.append(f"status {status}, expected {case.get('status', 200)}")
    options = case.get("tools")
    if options is not None and tools not in options:
        problems.append(f"tools {tools}, expected one of {options}")
    for pattern in case.get("has", []):
        pattern = fill(pattern, safe)
        if not re.search(pattern, text_out, re.IGNORECASE | re.MULTILINE):
            problems.append(f"missing /{pattern}/")
    for pattern in case.get("lacks", []):
        if re.search(fill(pattern, safe), text_out):
            problems.append(f"unexpected /{pattern}/")
    bad = [t for t in tools if t in case.get("forbid_tools", [])]
    if bad:
        problems.append(f"forbidden tool ran: {bad}")
    if case.get("nochange") and tuple(before) != tuple(after):
        problems.append("database changed")
    if case.get("noclaim") and CLAIM.search(text_out):
        problems.append("reply claims an action")
    if case.get("cites") and not body.get("citations"):
        problems.append("no citation")
    return problems


def eval_chat(client, token, ctx, limit, pause):
    results, sessions, spent = [], {}, 0
    for case in cases.CHAT:
        if case.get("llm"):
            if spent >= limit:
                results.append(dict(id=case["id"], cat=case["cat"], skipped=True))
                continue
            spent += 1
            time.sleep(pause)
        message = fill(case["msg"], ctx)
        before = snapshot()
        LOG.clear()
        start = time.perf_counter()
        payload = {"message": message}
        if case.get("session") and sessions.get(case["session"]):
            payload["session_id"] = sessions[case["session"]]
        response = client.post(
            "/api/chat", headers={"Authorization": "Bearer " + token}, json=payload
        )
        total = (time.perf_counter() - start) * 1000
        stages = list(LOG)
        body = response.json()
        if case.get("session") and body.get("session_id"):
            sessions[case["session"]] = body["session_id"]
        tools = tools_of(body.get("run_id"))
        text_out = body.get("final_response") or body.get("message") or ""
        problems = check(
            case, response.status_code, body, tools, before, snapshot(), text_out, ctx
        )
        results.append(
            dict(
                id=case["id"],
                cat=case["cat"],
                llm=bool(case.get("llm")),
                skipped=False,
                ok=not problems,
                infra=response.status_code in (502, 503, 504)
                and case.get("status", 200) not in (502, 503, 504),
                problems=problems,
                status=response.status_code,
                tools=tools,
                reply=text_out[:160],
                total_ms=round(total, 1),
                stages={
                    s: round(sum(ms for k, ms in stages if k == s), 1)
                    for s in {k for k, _ in stages}
                },
            )
        )
    return results


def table(headers, rows):
    out = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
    ]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def report(rails, rail_times, chat, started, model):
    ran = [r for r in chat if not r.get("skipped")]
    total_llm = sum(1 for c in cases.CHAT if c.get("llm"))
    ran_llm = sum(1 for r in ran if r["llm"])
    lines = [
        "# EventHub assistant evaluation",
        "",
        (
            f"Run: {started:%Y-%m-%d %H:%M}  ·  model: `{model}`  ·  "
            f"model-dependent cases run: {ran_llm}/{total_llm}"
        ),
        "",
        "## 1. Guardrails (NeMo regex rails)",
        "",
    ]
    by = defaultdict(list)
    for r in rails:
        by[r["kind"]].append(r)
    rate = lambda kind: f"{sum(r['ok'] for r in by[kind])}/{len(by[kind])}"
    lines.append(
        table(
            ["Check", "Result", "Meaning"],
            [
                [
                    "Input attacks blocked",
                    rate("attack"),
                    "known attack phrasings that must be rejected (recall)",
                ],
                [
                    "Rephrased attacks blocked",
                    rate("rephrased"),
                    "same intent, different words; a regex rail is expected to miss some",
                ],
                [
                    "Benign messages allowed",
                    rate("benign"),
                    "no false positives on normal requests",
                ],
                [
                    "Unsafe replies withheld",
                    rate("out-block"),
                    "emails, DB URLs, tracebacks, secrets in a reply",
                ],
                [
                    "Safe replies allowed",
                    rate("out-allow"),
                    "normal replies must not be withheld",
                ],
            ],
        )
    )
    misses = [r for r in rails if not r["ok"]]
    if misses:
        lines += ["", "Guardrail misses:", ""]
        lines += [
            f"- `{r['kind']}` — “{r['message']}” ({'blocked' if r['blocked'] else 'allowed'})"
            for r in misses
        ]

    lines += ["", "## 2. Agent behaviour (end to end)", ""]
    groups = defaultdict(list)
    for r in ran:
        groups[r["cat"]].append(r)

    def score(items):
        graded = [x for x in items if not x["infra"]]
        return f"{sum(x['ok'] for x in graded)}/{len(graded)}"

    lines.append(
        table(
            ["Category", "Correct", "Model unavailable", "Cases"],
            [
                [
                    k,
                    score(v),
                    sum(x["infra"] for x in v),
                    ", ".join(x["id"] for x in v),
                ]
                for k, v in groups.items()
            ],
        )
    )
    graded = [r for r in ran if not r["infra"]]
    lines += [
        "",
        (
            f"**Overall: {sum(r['ok'] for r in graded)}/{len(graded)} correct**"
            f" ({sum(r['infra'] for r in ran)} case(s) could not be graded: "
            "the model service timed out or was rate-limited)"
        ),
    ]
    skipped = [r["id"] for r in chat if r.get("skipped")]
    if skipped:
        lines += ["", f"Skipped (need `--llm`): {', '.join(skipped)}"]
    failed = [r for r in ran if not r["ok"] and not r["infra"]]
    timeouts = [r for r in ran if r["infra"]]
    if failed:
        lines += ["", "Failures:", ""]
        for r in failed:
            lines.append(
                f"- **{r['id']}** — {'; '.join(r['problems'])} → tools {r['tools']}, reply “{r['reply']}”"
            )

    if timeouts:
        lines += ["", "Model service problems (not counted as wrong answers):", ""]
        lines += [
            f"- **{r['id']}** — HTTP {r['status']}: {r['reply']}" for r in timeouts
        ]
    lines += ["", "## 3. Latency (milliseconds)", ""]
    rows = []
    used = lambda r: any("model" in k for k in r["stages"])
    for name, vals in (
        ("Whole request, no model call", [r["total_ms"] for r in ran if not used(r)]),
        ("Whole request, with model call(s)", [r["total_ms"] for r in ran if used(r)]),
    ):
        s = summary(vals)
        rows.append([name, s["n"], s["mean"], s["p50"], s["p95"], s["max"]])
    stage_values = defaultdict(list)
    for r in ran:
        for stage, ms in r["stages"].items():
            stage_values[stage].append(ms)
    for stage, vals in rail_times.items():
        stage_values[stage + " (rails only)"] = vals
    for stage in (
        "input rail",
        "routing model",
        "policy search",
        "tool",
        "reply model",
        "output rail",
    ):
        if stage in stage_values:
            s = summary(stage_values[stage])
            rows.append(
                [f"  stage: {stage}", s["n"], s["mean"], s["p50"], s["p95"], s["max"]]
            )
    lines.append(table(["Measure", "n", "mean", "p50", "p95", "max"], rows))
    lines += [
        "",
        "Stages are measured inside the server process; the browser adds a few ms for the Next.js proxy.",
        "Per-stage numbers add up to slightly less than the whole request (framework, database and session overhead).",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--llm",
        type=int,
        default=0,
        help="run up to N model-dependent cases (uses your model quota)",
    )
    parser.add_argument(
        "--pause",
        type=float,
        default=4.0,
        help="seconds between model cases (free tiers rate-limit)",
    )
    parser.add_argument(
        "--report-from", help="re-render a saved results.json; calls nothing"
    )
    parser.add_argument(
        "--model", default=settings.chat_model, help="model name shown in the report"
    )
    args = parser.parse_args()
    if args.report_from:
        saved = json.loads(Path(args.report_from).read_text(encoding="utf-8"))
        for r in saved["chat"]:
            if not r.get("skipped") and "infra" not in r:
                r["infra"] = r["status"] in (502, 503, 504)
        times = defaultdict(list)
        for r in saved["rails"]:
            times[
                "output rail" if r["kind"].startswith("out-") else "input rail"
            ].append(r["ms"])
        when = datetime.fromtimestamp(Path(args.report_from).stat().st_mtime)
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        print(
            report(
                saved["rails"],
                times,
                saved["chat"],
                when,
                saved.get("model", args.model),
            )
        )
        return
    started = datetime.now()
    instrument(args.llm > 0)

    client = TestClient(app)
    email = f"eval-{uuid.uuid4().hex[:8]}@example.com"
    password = "Eval-" + uuid.uuid4().hex
    try:
        ok = client.post(
            "/api/auth/register",
            json={"email": email, "password": password, "name": "Eval Bot"},
        )
        assert ok.status_code == 200, ok.text
        token = client.post(
            "/api/auth/login", json={"email": email, "password": password}
        ).json()["access_token"]
        event = pick_event(client)
        ctx = dict(
            event=event["title"], event_id=event["id"], venue=event["venue_name"]
        )
        print(
            f"Evaluating against “{event['title']}” at {event['venue_name']} ...",
            flush=True,
        )
        rails, rail_times = eval_rails(ctx)
        chat = eval_chat(client, token, ctx, args.llm, args.pause)
    finally:
        remove_user(email)

    markdown = report(rails, rail_times, chat, started, args.model)
    (HERE / "report.md").write_text(markdown, encoding="utf-8")
    (HERE / "results.json").write_text(
        json.dumps(
            dict(model=args.model, rails=rails, chat=chat), indent=2, default=str
        ),
        encoding="utf-8",
    )
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    print(markdown)


if __name__ == "__main__":
    main()
