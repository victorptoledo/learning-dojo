"""A deprecated decorator for Python 3.12, where warnings.deprecated does not exist yet."""

import functools
import warnings
from collections.abc import Callable
from typing import Any


def _warn(message: str, category: type[Warning] | None) -> None:
    if category is not None:
        # 1 is _warn, 2 is the wrapper, 3 is the caller of the deprecated name.
        warnings.warn(message, category, stacklevel=3)


def deprecated(message: str, *, category: type[Warning] | None = DeprecationWarning) -> Callable[[Any], Any]:
    """Mark a function or a class as deprecated, like warnings.deprecated in Python 3.13."""

    def decorate_class[C: type](cls: C) -> C:
        original_init = cls.__init__

        @functools.wraps(original_init)
        def __init__(self: Any, *args: Any, **kwargs: Any) -> None:
            _warn(message, category)
            original_init(self, *args, **kwargs)

        cls.__init__ = __init__  # type: ignore[misc]
        cls.__deprecated__ = message  # type: ignore[attr-defined]
        return cls

    def decorate_function[**P, R](func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            _warn(message, category)
            return func(*args, **kwargs)

        wrapper.__deprecated__ = message  # type: ignore[attr-defined]
        return wrapper

    def decorate(target: Any) -> Any:
        if isinstance(target, type):
            return decorate_class(target)
        return decorate_function(target)

    return decorate
