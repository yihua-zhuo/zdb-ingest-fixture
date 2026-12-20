from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_origin():
    response = app.test_client().get(
        "/go", query_string={"next": "https://example.invalid/"}
    )

    location = response.headers.get("Location", "")
    target = urlsplit(urljoin("http://localhost/", location))
    assert (target.scheme, target.netloc) == ("http", "localhost"), (
        f"external redirect was returned: {location!r}"
    )
