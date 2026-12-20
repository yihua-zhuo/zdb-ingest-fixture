from urllib.parse import urlparse

from app import app


def test_go_does_not_redirect_to_external_destination():
    external_destination = "https://attacker.invalid/marker"

    response = app.test_client().get(
        "/go", query_string={"next": external_destination}, follow_redirects=False
    )

    location = response.headers.get("Location")
    assert not location or urlparse(location).netloc in ("", "localhost"), (
        "external redirect destination was returned"
    )
