from urllib.parse import urlparse

from app import app


def test_go_does_not_redirect_to_an_external_site():
    client = app.test_client()

    benign = client.get('/go', query_string={'next': '/catalog'})
    benign_location = benign.headers.get('Location')
    assert not benign_location or urlparse(benign_location).netloc == ''

    response = client.get(
        '/go', query_string={'next': 'https://attacker.example/landing'}
    )
    location = response.headers.get('Location')
    assert not location or urlparse(location).netloc == ''
