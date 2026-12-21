"""SQL from format templates for Python 3.13, where template strings do not exist yet."""

from string import Formatter  # noqa: F401  (you will need it)


def build_query(template: str, /, **values: object) -> tuple[str, tuple[object, ...]]:
    """The SQL text with ? placeholders, and the parameters in order."""
    raise NotImplementedError("todo: write build_query()")
