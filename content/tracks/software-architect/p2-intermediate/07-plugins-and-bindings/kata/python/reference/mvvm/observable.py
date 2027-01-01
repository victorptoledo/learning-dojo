from collections.abc import Callable


class Observable[T]:
    """A value a view can bind to."""

    def __init__(self, initial: T) -> None:
        self._value = initial
        self._listeners: list[Callable[[T], None]] = []

    @property
    def value(self) -> T:
        return self._value

    @value.setter
    def value(self, new_value: T) -> None:
        if new_value == self._value:
            return
        self._value = new_value
        for listener in list(self._listeners):
            listener(new_value)

    def subscribe(self, listener: Callable[[T], None]) -> Callable[[], None]:
        """Calls the listener now and after every change; call the result to unsubscribe."""
        self._listeners.append(listener)
        listener(self._value)
        return lambda: self._listeners.remove(listener)
