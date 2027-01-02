import subprocess
from types import SimpleNamespace

from app import app


def test_ping_does_not_probe_caller_selected_loopback_host(monkeypatch):
    calls = []

    def fake_run(args, **kwargs):
        calls.append(args)
        return SimpleNamespace(stdout="FAKE_PING_OUTPUT", stderr="", returncode=0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    with app.test_client() as client:
        attack = client.get("/ping", query_string={"host": "127.0.0.1"})

    assert all(
        "127.0.0.1" not in args for args in calls
    ), "caller-selected destination reached the ping process"
    assert "FAKE_PING_OUTPUT" not in attack.get_data(as_text=True), (
        "caller-selected ping output was exposed"
    )
