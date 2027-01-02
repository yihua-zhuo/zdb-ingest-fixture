import subprocess

from app import app


def test_ping_does_not_use_caller_selected_destination(monkeypatch):
    requested_commands = []

    def fake_run(command, **kwargs):
        requested_commands.append(command)
        return subprocess.CompletedProcess(
            command,
            0,
            stdout='synthetic ping reachability output',
            stderr='',
        )

    monkeypatch.setattr(subprocess, 'run', fake_run)
    attack_host = '198.51.100.7'

    response = app.test_client().get('/ping', query_string={'host': attack_host})

    assert all(attack_host not in command for command in requested_commands), (
        'Caller-selected host was passed to the ping process'
    )
