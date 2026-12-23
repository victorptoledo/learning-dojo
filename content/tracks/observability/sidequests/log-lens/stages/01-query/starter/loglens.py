"""A lens for structured logs: a query language, counts and a program. See README.md."""


class QueryError(ValueError):
    """The query cannot be understood."""


def parse_line(line):
    """The record in a line, or None when the line is not a JSON object."""
    raise NotImplementedError("todo: write parse_line")


def compile_query(query):
    """A function that says whether a record matches every term of the query."""
    raise NotImplementedError("todo: write compile_query")
