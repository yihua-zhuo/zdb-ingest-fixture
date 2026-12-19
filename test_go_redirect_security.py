from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    attacker_destination = "https://attacker.invalid/landing"
    response = app.test_client().get(
        "/go",
        query_string={"next": attacker_destination},
        base_url="http://service.test",
    )
    location = urlsplit(response.headers.get("Location", ""))

    assert location.hostname in (None, "service.test"), (
        f"redirect escaped service origin: {response.headers.get('Location')!r}"
    )
