from urllib.parse import urljoin, urlsplit

from app import app


def test_go_keeps_redirects_on_the_application_host():
    client = app.test_client()
    response = client.get(
        '/go',
        query_string={'next': 'https://attacker.invalid/'},
        base_url='http://localhost',
    )
    location = response.headers.get('Location', '')
    destination = urlsplit(urljoin('http://localhost/go', location))

    assert destination.hostname == 'localhost', (
        'redirect target must stay on the application host'
    )
