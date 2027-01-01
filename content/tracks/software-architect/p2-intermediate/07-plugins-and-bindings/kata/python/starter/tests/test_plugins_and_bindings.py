from dataclasses import dataclass

from microkernel.kernel import Kernel, KernelContext
from mvvm.observable import Observable


@dataclass
class Recorder:
    """A plugin that only notes that it started."""

    id: str
    requires: list[str]
    order: list[str]

    def start(self, context: KernelContext) -> None:
        self.order.append(self.id)


def test_a_plugin_starts_after_the_one_it_requires():
    order: list[str] = []
    kernel = Kernel()
    kernel.register(Recorder("app", ["db"], order))
    kernel.register(Recorder("db", [], order))
    kernel.start()
    assert order == ["db", "app"]


def test_a_subscriber_sees_the_current_value_and_changes():
    count, seen = Observable(1), []
    count.subscribe(seen.append)
    count.value = 2
    assert seen == [1, 2]
