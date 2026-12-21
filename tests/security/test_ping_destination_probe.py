import subprocess

from app import app


def test_ping_does_not_probe_a_caller_selected_host(monkeypatch):
    requested_host = "192.0.2.1"
    invoked_commands = []

    def stub_run(command, *args, **kwargs):
        invoked_commands.append(command)
        return subprocess.CompletedProcess(
            command,
            0,
            stdout="stubbed ICMP response",
            stderr="",
        )

    monkeypatch.setattr(subprocess, "run", stub_run)
    response = app.test_client().get("/ping", query_string={"host": requested_host})

    assert all(
        requested_host not in str(argument)
        for command in invoked_commands
        for argument in command
    ), "caller-selected destination reached ping"
    assert "stubbed ICMP response" not in response.get_data(as_text=True)
