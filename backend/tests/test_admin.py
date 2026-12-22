from uuid import uuid4

from test_backend import call, client, create


def test_overview_is_admin_only(admin, members):
    for token in (members[0], ""):
        r = client.get(
            "/api/admin/overview",
            headers={"Authorization": f"Bearer {token}"} if token else {},
        )
        assert r.status_code in (401, 403)
    assert (
        client.get(
            "/api/admin/events/" + str(uuid4()) + "/attendees",
            headers={"Authorization": f"Bearer {members[0]}"},
        ).status_code
        == 403
    )


def test_overview_counts_registrations(admin, booking, members):
    booking["title"] = "Overview " + uuid4().hex
    event_id = create(admin, booking).split("/")[1]
    before = call("GET", "admin/overview", admin, params={"days": 7})
    call("POST", f"events/{event_id}/register", members[0])
    after = call("GET", "admin/overview", admin, params={"days": 7})

    assert after["totals"]["confirmed"] == before["totals"]["confirmed"] + 1
    assert after["totals"]["upcoming_booked"] == before["totals"]["upcoming_booked"] + 1
    assert len(after["registrations_by_day"]) == 7
    assert (
        sum(d["made"] for d in after["registrations_by_day"])
        == sum(d["made"] for d in before["registrations_by_day"]) + 1
    )
    row = next(e for e in after["events"] if e["id"] == event_id)
    assert row["registered"] == 1 and row["state"] == "upcoming"
    assert row["capacity"] == booking["capacity"]
    recent = after["recent_registrations"]
    assert 0 < len(recent) <= 15
    assert {"name", "email", "event", "status", "registered_at"} <= recent[0].keys()
    assert any(c["category"] == row["category"] for c in after["categories"])

    people = call("GET", f"admin/events/{event_id}/attendees", admin)
    assert [p["status"] for p in people] == ["CONFIRMED"]
    assert "@" in people[0]["email"]

    call("DELETE", f"events/{event_id}/register", members[0])
    final = call("GET", "admin/overview", admin, params={"days": 7})
    assert final["totals"]["confirmed"] == before["totals"]["confirmed"]
    assert final["totals"]["cancelled"] == before["totals"]["cancelled"] + 1


def test_overview_rejects_bad_range(admin):
    for days in (0, 366):
        r = client.get(
            "/api/admin/overview",
            params={"days": days},
            headers={"Authorization": f"Bearer {admin}"},
        )
        assert r.status_code == 422
