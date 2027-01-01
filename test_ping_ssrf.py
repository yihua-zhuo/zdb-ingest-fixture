import subprocess

from app import app


def test_ping_does_not_return_probe_output(monkeypatch):
    calls = []

    def fake_run(args, **kwargs):
        calls.append(args)
        return subprocess.CompletedProcess(
            args,
            0,
            stdout='synthetic ping output',
            stderr='',
        )

    monkeypatch.setattr(subprocess, 'run', fake_run)

    response = app.test_client().get('/ping', query_string={'host': '127.0.0.1'})

    assert not calls, 'ping was invoked for a caller-supplied loopback host'
    assert 'synthetic ping output' not in response.get_data(as_text=True)
