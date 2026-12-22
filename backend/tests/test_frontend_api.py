from uuid import uuid4

from test_backend import call, client, create
from test_chat import send


def test_discovery_and_bookmarks(admin, members, booking):
    booking["category"] = "Music"
    key = create(admin, booking).split("/")[-1]
    public = next(item for item in call("GET", "discover") if item["id"] == key)
    assert public["category"] == "Music" and public["venue_name"]
    assert "created_by" not in public and "description" not in public
    url = "bookmarks/" + key
    call("PUT", url, code=401)
    for _ in range(2):
        call("PUT", url, members[0])
    assert call("GET", "bookmarks", members[0]).count(key) == 1
    assert key not in call("GET", "bookmarks", members[1])
    call("DELETE", url, members[0])
    assert key not in call("GET", "bookmarks", members[0])
    call("DELETE", "events/" + key, admin)
    assert all(item["id"] != key for item in call("GET", "discover"))


def test_redacted_trace_and_latency(admin, members, booking, capsys):
    key = create(admin, booking).split("/")[-1]
    out = send(members[0], "Cancel event " + key, status=403)
    path = "agent-runs/" + out["run_id"] + "/trace"
    call("GET", path, members[0], code=403)
    trace = call("GET", path, admin)
    assert trace["request_id"] == out["request_id"]
    assert trace["error"] == "403" and trace["calls"][0]["error"]
    marker = "private" + uuid4().hex
    other = send(members[0], "Find " + marker + " this weekend.")
    summary = call("GET", "agent-runs/" + other["run_id"] + "/trace", admin)
    assert marker not in str(summary)
    call("GET", "metrics", members[0], code=403)
    counters = call("GET", "metrics", admin)
    assert {
        "eventhub.agent.duration",
        "eventhub.tool.duration",
        "http.server.duration",
    } <= {row["name"] for row in counters}
    assert all(row["mean_ms"] >= 0 for row in counters)
    logs = capsys.readouterr().out
    assert other["run_id"] in logs and marker not in logs and members[0] not in logs


def test_error_correlation():
    rid = str(uuid4())
    r = client.get("/api/users", headers={"X-Request-ID": rid})
    assert (
        r.status_code == 401
        and r.headers["x-request-id"] == rid == r.json()["request_id"]
    )
