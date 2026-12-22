from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_site():
    client = app.test_client()
    response = client.get('/go', query_string={'next': 'https://evil.example.net/welcome'})
    location = response.headers.get('Location', '')
    destination = urlsplit(location)

    assert not destination.scheme and not destination.netloc, (
        f'external redirect location: {location}'
    )
