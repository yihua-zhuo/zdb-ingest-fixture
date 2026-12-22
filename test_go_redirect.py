from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_site():
    client = app.test_client()

    default_response = client.get('/go')
    assert default_response.status_code == 302
    assert default_response.headers['Location'] == '/'

    response = client.get('/go', query_string={'next': 'https://example.invalid/'})

    location = response.headers.get('Location')
    if location:
        destination = urlsplit(urljoin('http://localhost/', location))
        assert destination.netloc == 'localhost', 'external redirect was returned'
