"""Checks an OpenAPI document against the company's API style guide (see README.md)."""

from finding import Finding


def lint(text: str) -> list[Finding]:
    """Every finding in the document, sorted by pointer, then rule, then message."""
    raise NotImplementedError("todo ")
