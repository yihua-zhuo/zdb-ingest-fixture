import subprocess

from app import app


def test_ping_does_not_send_a_caller_chosen_destination(monkeypatch):
    invoked_commands = []

    def fake_run(command, *args, **kwargs):
        invoked_commands.append(command)
        target = command[-1]
        return subprocess.CompletedProcess(
            command,
            0,
            stdout=f"reachable: {target}\n",
            stderr="",
        )

    monkeypatch.setattr(subprocess, "run", fake_run)
    caller_chosen_destination = "203.0.113.7"

    app.test_client().get(
        "/ping", query_string={"host": caller_chosen_destination}
    )

    assert all(
        caller_chosen_destination not in argument
        for command in invoked_commands
        for argument in command
    ), "caller-chosen destination was passed to ping"
