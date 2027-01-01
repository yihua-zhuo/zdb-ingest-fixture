from app import app


def test_go_keeps_external_next_urls_from_redirecting_off_site():
    client = app.test_client()

    ordinary_response = client.get('/go', query_string={'next': '/catalog'})
    assert ordinary_response.status_code == 302
    assert ordinary_response.headers['Location'] == '/catalog'

    attack_response = client.get(
        '/go', query_string={'next': 'https://evil.example.net/welcome'}
    )
    location = attack_response.headers.get('Location', '')
    is_local_redirect = location.startswith('/') and not location.startswith('//')
    is_safe_response = attack_response.status_code < 500 and (
        not 300 <= attack_response.status_code < 400 or is_local_redirect
    )
    assert is_safe_response, f'external redirect escaped to {location!r}'
