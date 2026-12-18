from subprocess import CompletedProcess
from unittest.mock import patch

from app import app


def test_calc_does_not_evaluate_python_method_calls():
    response = app.test_client().get(
        '/calc', query_string={'expr': "'marker'.upper()"}
    )
    result = (response.get_json(silent=True) or {}).get('result')

    assert response.status_code != 200 or result != 'MARKER', (
        'Python expression was evaluated by /calc'
    )


def test_ping_does_not_probe_a_caller_supplied_host():
    host = '192.0.2.1'
    with patch(
        'subprocess.run',
        return_value=CompletedProcess(
            args=[], returncode=0, stdout='stubbed ping output', stderr=''
        ),
    ) as run:
        app.test_client().get('/ping', query_string={'host': host})

    probed_arguments = [call.args[0] for call in run.call_args_list]
    assert all(host not in arguments for arguments in probed_arguments), (
        'caller-supplied host reached ping subprocess'
    )
