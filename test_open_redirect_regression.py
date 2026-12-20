from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    response = app.test_client().get(
        '/go', query_string={'next': 'https://evil.example.net/welcome'}
    )

    location = response.headers.get('Location')
    if location is not None:
        destination = urlsplit(urljoin('http://localhost/', location))
        assert destination.netloc == 'localhost'
