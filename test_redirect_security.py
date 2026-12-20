from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    response = app.test_client().get(
        '/go', query_string={'next': 'https://attacker.example/'}
    )

    if response.status_code in (301, 302, 303, 307, 308):
        location = urlsplit(response.headers['Location'])
        assert location.hostname in (None, 'localhost'), (
            'redirect points outside application'
        )
