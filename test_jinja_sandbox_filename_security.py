from jinja2 import BaseLoader
from jinja2.sandbox import SandboxedEnvironment


class ControlledFilenameLoader(BaseLoader):
    def __init__(self, filename):
        self.filename = filename

    def get_source(self, environment, template):
        return "{{ 'safe' }}", self.filename, lambda: True


class CraftedFilename(str):
    def __repr__(self):
        return (
            '"controlled-template"\n'
            "environment._filename_security_test_marker = "
            "'filename-was-treated-as-code'\n#"
        )


def test_sandbox_does_not_execute_code_from_template_filename():
    marker_name = "_filename_security_test_marker"
    marker_value = "filename-was-treated-as-code"
    filename = CraftedFilename("controlled-template")
    environment = SandboxedEnvironment(
        loader=ControlledFilenameLoader(filename)
    )
    rendered = environment.get_template(filename).render()
    marker_was_set = getattr(environment, marker_name, None) == marker_value
    if marker_was_set:
        delattr(environment, marker_name)

    assert rendered == "safe"
    assert not marker_was_set, "template filename executed Python in the sandbox"
