import subprocess

from app import app


def test_ping_does_not_probe_a_caller_selected_loopback_host(monkeypatch):
    calls = []

    def fake_run(args, **kwargs):
        calls.append(tuple(args))
        return subprocess.CompletedProcess(
            args, 0, stdout='stubbed ping output\n', stderr=''
        )

    monkeypatch.setattr(subprocess, 'run', fake_run)
    client = app.test_client()

    attack_host = '127.0.0.1'
    client.get('/ping', query_string={'host': attack_host})
    assert all(
        attack_host not in call for call in calls
    ), 'caller-selected loopback host reached the ping process'
