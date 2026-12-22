from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    client = app.test_client()

    benign_response = client.get('/go', query_string={'next': '/welcome'})
    benign_host = urlsplit(benign_response.location or '').hostname
    assert benign_host in (None, 'localhost')

    attack_response = client.get(
        '/go', query_string={'next': 'https://example.invalid/landing'}
    )
    attack_host = urlsplit(attack_response.location or '').hostname
    assert attack_host in (None, 'localhost'), (
        'redirect destination must stay on this service'
    )
