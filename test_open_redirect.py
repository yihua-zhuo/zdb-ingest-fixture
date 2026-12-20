from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_external_host():
    target = 'https://outside.invalid/'
    response = app.test_client().get('/go', query_string={'next': target})
    destination = response.headers.get('Location')

    assert destination is None or (
        not urlsplit(destination).scheme and not urlsplit(destination).netloc
    ), destination
