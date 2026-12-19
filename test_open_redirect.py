from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_next_url():
    client = app.test_client()
    response = client.get('/go?next=https://attacker.example/marker')

    location = response.headers.get('Location', '')
    assert not urlsplit(location).netloc, f'external redirect was allowed: {location}'
