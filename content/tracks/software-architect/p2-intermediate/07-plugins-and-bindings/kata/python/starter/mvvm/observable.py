from collections.abc import Callable


class Observable[T]:
    """A value a view can bind to."""

    def __init__(self, initial: T) -> None:
        self._value = initial

    @property
    def value(self) -> T:
        return self._value

    @value.setter
    def value(self, new_value: T) -> None:
        raise NotImplementedError("todo change the value and notify")

    def subscribe(self, listener: Callable[[T], None]) -> Callable[[], None]:
        """Calls the listener now and after every change; call the result to unsubscribe."""
        raise NotImplementedError("todo add the listener")
