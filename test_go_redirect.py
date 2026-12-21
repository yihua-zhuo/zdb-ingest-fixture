from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    client = app.test_client()
    response = client.get('/go', query_string={'next': 'https://attacker.invalid/marker'})

    destination = urlsplit(urljoin('http://localhost/', response.headers.get('Location', '')))
    assert destination.netloc in ('', 'localhost'), 'external redirect accepted for next parameter'
