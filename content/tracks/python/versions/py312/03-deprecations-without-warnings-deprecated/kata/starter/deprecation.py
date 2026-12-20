"""A deprecated decorator for Python 3.12, where warnings.deprecated does not exist yet."""

from collections.abc import Callable
from typing import Any


def deprecated(message: str, *, category: type[Warning] | None = DeprecationWarning) -> Callable[[Any], Any]:
    """Mark a function or a class as deprecated, like warnings.deprecated in Python 3.13."""
    raise NotImplementedError("todo: write deprecated()")
