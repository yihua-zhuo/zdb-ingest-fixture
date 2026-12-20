from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_origin():
    attack_url = 'https://example.test/marker'

    with app.test_client() as client:
        response = client.get('/go', query_string={'next': attack_url})

    destination = urlsplit(urljoin(response.request.host_url, response.headers.get('Location', '')))
    request_origin = urlsplit(response.request.host_url)

    assert (destination.scheme, destination.netloc) == (
        request_origin.scheme,
        request_origin.netloc,
    ), 'redirect points to an external destination'
