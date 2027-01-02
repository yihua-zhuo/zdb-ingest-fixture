from urllib.parse import urljoin, urlparse

from app import app


def test_go_keeps_external_next_destinations_on_this_origin():
    client = app.test_client()

    ordinary = client.get('/go?next=/catalog')
    assert ordinary.status_code == 302
    assert ordinary.headers['Location'] == '/catalog'

    attack = client.get('/go?next=https://evil.example.net/')
    destination = urlparse(urljoin('http://localhost/', attack.headers.get('Location', '')))
    assert attack.status_code >= 400 or destination.hostname == 'localhost', (
        'redirect destination must stay on this application\'s origin'
    )
