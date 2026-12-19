from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_external_destination():
    response = app.test_client().get(
        '/go', query_string={'next': 'https://outside.invalid/landing'}
    )

    destination = urlsplit(response.headers.get('Location', ''))
    assert destination.netloc == ''
