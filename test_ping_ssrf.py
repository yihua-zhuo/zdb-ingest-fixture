import subprocess
from types import SimpleNamespace

from app import app


def test_ping_does_not_probe_a_loopback_destination(monkeypatch):
    calls = []

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        return SimpleNamespace(stdout='simulated ping output', returncode=0)

    monkeypatch.setattr(subprocess, 'run', fake_run)

    app.test_client().get('/ping', query_string={'host': '127.0.0.1'})

    assert not calls, 'the server must not ping a caller-selected loopback host'
