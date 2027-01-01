from collections.abc import Mapping, Sequence
from enum import Enum, auto
from typing import Any, Protocol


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


class _Context:
    """The services one plugin provides, on top of those the kernel already has."""

    def __init__(self, services: Mapping[type, Any]) -> None:
        self._services = services
        self.provided: dict[type, Any] = {}

    def provide[T](self, kind: type[T], service: T) -> None:
        if kind in self._services or kind in self.provided:
            raise RuntimeError(f"{kind.__name__} is already provided")
        self.provided[kind] = service

    def lookup[T](self, kind: type[T]) -> T | None:
        return self.provided.get(kind, self._services.get(kind))


class Kernel:
    """The core of a microkernel architecture: registers plugins and starts them."""

    def __init__(self) -> None:
        self._plugins: dict[str, Plugin] = {}
        self._services: dict[type, Any] = {}

    def register(self, plugin: Plugin) -> None:
        if plugin.id in self._plugins:
            raise ValueError(f"duplicate plugin id {plugin.id}")
        self._plugins[plugin.id] = plugin

    def start(self) -> dict[str, PluginState]:
        states: dict[str, PluginState] = {}
        for plugin in self._order():
            states[plugin.id] = self._run(plugin, states)
        return states

    def service[T](self, kind: type[T]) -> T | None:
        return self._services.get(kind)

    def _order(self) -> list[Plugin]:
        """Works the whole order out first, so a cycle is reported before anything starts."""
        waiting, order = list(self._plugins.values()), []
        handled: set[str] = set()
        while waiting:
            for plugin in waiting:
                if handled.issuperset(plugin.requires) or not self._plugins.keys() >= set(
                    plugin.requires
                ):
                    break
            else:
                raise RuntimeError(f"dependency cycle among {[plugin.id for plugin in waiting]}")
            waiting.remove(plugin)
            handled.add(plugin.id)
            order.append(plugin)
        return order

    def _run(self, plugin: Plugin, states: Mapping[str, PluginState]) -> PluginState:
        if any(states.get(required) is not PluginState.STARTED for required in plugin.requires):
            return PluginState.SKIPPED
        context = _Context(self._services)
        try:
            plugin.start(context)
        except Exception:
            return PluginState.FAILED
        self._services.update(context.provided)
        return PluginState.STARTED
