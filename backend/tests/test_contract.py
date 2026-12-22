import json
from pathlib import Path

from app.main import app


def test_required_routes():
    contract = json.loads(Path("../docs/openapi.json").read_text())
    runtime = app.openapi()["paths"]
    required = {(path, verb) for path, ops in contract["paths"].items() for verb in ops}
    assert len(required) == 28
    for path, verb in required:
        operation = runtime[path][verb]
        assert bool(operation.get("security")) == (
            contract["paths"][path][verb]["x-access"] != "public"
        )
        assert {
            p["name"].lower() if p["in"] == "header" else p["name"]
            for p in operation.get("parameters", [])
        } == {
            p["name"].lower() if p["in"] == "header" else p["name"]
            for p in contract["paths"][path][verb]["parameters"]
        }
