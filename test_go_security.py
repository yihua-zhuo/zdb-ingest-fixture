from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_site():
    client = app.test_client()

    benign_response = client.get('/go', query_string={'next': '/dashboard'})
    assert benign_response.status_code == 302
    assert urlsplit(urljoin('http://localhost/', benign_response.headers['Location'])).netloc == 'localhost'

    response = client.get('/go', query_string={'next': 'https://outside.example/marker'})

    if 300 <= response.status_code < 400:
        location = response.headers.get('Location', '')
        destination = urlsplit(urljoin('http://localhost/', location))
        assert (destination.scheme, destination.netloc) == ('http', 'localhost'), (
            'redirect must stay on this application; got ' + location
        )
