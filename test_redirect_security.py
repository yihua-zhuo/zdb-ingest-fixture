from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    client = app.test_client()
    response = client.get('/go?next=https://attacker.example/landing')

    location = response.headers.get('Location', '')
    assert not (
        response.status_code < 400
        and urlsplit(location).netloc == 'attacker.example'
    ), 'external redirect host was preserved'
