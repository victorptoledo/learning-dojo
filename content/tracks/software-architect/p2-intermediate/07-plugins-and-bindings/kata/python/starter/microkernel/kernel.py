from collections.abc import Sequence
from enum import Enum, auto
from typing import Protocol


class PluginState(Enum):
    """What became of a plugin. Do not change it."""

    STARTED = auto()  # start() returned normally
    FAILED = auto()  # start() raised
    SKIPPED = auto()  # never started: a plugin it requires is missing, failed or was skipped


class KernelContext(Protocol):
    """What the kernel offers a starting plugin: a registry of services. Do not change it."""

    def provide[T](self, kind: type[T], service: T) -> None: ...

    def lookup[T](self, kind: type[T]) -> T | None: ...


class Plugin(Protocol):
    """An extension the kernel loads. Plugins share services, never references to each other."""

    @property
    def id(self) -> str: ...

    @property
    def requires(self) -> Sequence[str]:
        """Ids of the plugins that must start before this one."""
        ...

    def start(self, context: KernelContext) -> None: ...


class Kernel:
    """The core of a microkernel architecture: registers plugins and starts them."""

    def __init__(self) -> None:
        raise NotImplementedError("todo initialise the kernel")

    def register(self, plugin: Plugin) -> None:
        raise NotImplementedError("todo register the plugin")

    def start(self) -> dict[str, PluginState]:
        raise NotImplementedError("todo start the plugins in dependency order")

    def service[T](self, kind: type[T]) -> T | None:
        raise NotImplementedError("todo look the service up")
