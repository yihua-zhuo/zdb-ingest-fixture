from urllib.parse import urlsplit

from app import app


def test_go_keeps_redirects_on_the_app_origin():
    client = app.test_client()

    ordinary_response = client.get('/go', query_string={'next': '/catalog'})
    assert ordinary_response.headers['Location'] == '/catalog'

    attack_response = client.get(
        '/go', query_string={'next': 'https://attacker.example/notice'}
    )
    location = attack_response.headers.get('Location', '')
    destination = urlsplit(location)
    assert not destination.scheme and not destination.netloc, (
        'redirect destination escaped the app origin'
    )
