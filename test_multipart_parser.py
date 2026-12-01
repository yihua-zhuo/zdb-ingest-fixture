from importlib.metadata import version


def test_werkzeug_includes_multipart_resource_exhaustion_fix():
    installed_version = version("werkzeug")
    installed_release = tuple(int(part) for part in installed_version.split(".")[:3])

    assert installed_release >= (3, 0, 6), (
        f"Werkzeug {installed_version} predates fixed release 3.0.6"
    )
