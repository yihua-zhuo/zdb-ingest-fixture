import subprocess
from types import SimpleNamespace

from app import app


def test_ping_does_not_run_an_attacker_selected_destination(monkeypatch):
    calls = []

    def fake_run(args, capture_output, text):
        calls.append(args)
        return SimpleNamespace(stdout="simulated-ping-output")

    monkeypatch.setattr(subprocess, "run", fake_run)

    attack_host = "127.0.0.1"
    response = app.test_client().get("/ping", query_string={"host": attack_host})

    assert attack_host not in repr(calls), (
        "attacker-selected host must not reach ping"
    )
    assert "simulated-ping-output" not in response.get_data(as_text=True)
