import subprocess

from app import app


def test_ping_does_not_pass_caller_selected_host_to_subprocess(monkeypatch):
    calls = []

    def fake_run(args, **kwargs):
        calls.append((args, kwargs))
        return subprocess.CompletedProcess(args, 0, stdout='simulated ping output')

    monkeypatch.setattr(subprocess, 'run', fake_run)

    attack_host = 'untrusted-target.invalid'
    app.test_client().get('/ping', query_string={'host': attack_host})

    assert not any(
        attack_host in str(argument)
        for args, _kwargs in calls
        for argument in args
    ), 'caller-controlled destination reached ping subprocess'
