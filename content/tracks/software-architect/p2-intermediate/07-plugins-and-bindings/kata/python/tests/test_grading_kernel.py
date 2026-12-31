from collections.abc import Callable
from dataclasses import dataclass, field

import pytest
from microkernel.kernel import Kernel, KernelContext, PluginState


class Clock:
    def __init__(self, now: int) -> None:
        self.now = now


class Greeter:
    def __init__(self, greeting: str) -> None:
        self.greeting = greeting


started: list[str] = []


@dataclass
class FakePlugin:
    id: str
    requires: list[str] = field(default_factory=list)
    body: Callable[[KernelContext], None] = lambda context: None

    def start(self, context: KernelContext) -> None:
        started.append(self.id)
        self.body(context)


@pytest.fixture(autouse=True)
def nothing_started():
    started.clear()


def kernel_with(*plugins: FakePlugin) -> Kernel:
    kernel = Kernel()
    for plugin in plugins:
        kernel.register(plugin)
    return kernel


def test_plugins_start_after_what_they_require_and_otherwise_in_registration_order():
    states = kernel_with(
        FakePlugin("reports", ["storage", "auth"]),
        FakePlugin("auth", ["storage"]),
        FakePlugin("ui"),
        FakePlugin("storage"),
    ).start()
    assert started == ["ui", "storage", "auth", "reports"]
    assert list(states) == started
    assert set(states.values()) == {PluginState.STARTED}


def test_plugins_share_services_through_the_kernel_only():
    def start_greeter(context: KernelContext) -> None:
        clock = context.lookup(Clock)
        assert clock is not None
        context.provide(Greeter, Greeter(f"hello at {clock.now}"))

    kernel = kernel_with(
        FakePlugin("greeter", ["clock"], start_greeter),
        FakePlugin("clock", [], lambda context: context.provide(Clock, Clock(42))),
    )
    kernel.start()
    greeter = kernel.service(Greeter)
    assert greeter is not None and greeter.greeting == "hello at 42"
    assert kernel.service(str) is None


def test_a_failing_plugin_is_isolated_and_its_dependents_are_skipped():
    def broken(context: KernelContext) -> None:
        context.provide(Clock, Clock(1))
        raise RuntimeError("boom")

    kernel = kernel_with(
        FakePlugin("broken", [], broken),
        FakePlugin("needs-broken", ["broken"]),
        FakePlugin("indirect", ["needs-broken"]),
        FakePlugin("fine"),
    )
    assert kernel.start() == {
        "broken": PluginState.FAILED,
        "needs-broken": PluginState.SKIPPED,
        "indirect": PluginState.SKIPPED,
        "fine": PluginState.STARTED,
    }
    assert started == ["broken", "fine"]
    assert kernel.service(Clock) is None, "services of a failed plugin are discarded"


def test_a_missing_requirement_skips_the_plugin():
    states = kernel_with(FakePlugin("export", ["pdf"]), FakePlugin("core")).start()
    assert states == {"export": PluginState.SKIPPED, "core": PluginState.STARTED}
    assert started == ["core"]


def test_duplicate_ids_are_refused():
    kernel = kernel_with(FakePlugin("a"))
    with pytest.raises(ValueError):
        kernel.register(FakePlugin("a"))


def test_a_cycle_is_reported_before_anything_starts():
    kernel = kernel_with(FakePlugin("free"), FakePlugin("x", ["y"]), FakePlugin("y", ["x"]))
    with pytest.raises(RuntimeError):
        kernel.start()
    assert started == []


def test_a_service_can_be_provided_only_once():
    kernel = kernel_with(
        FakePlugin("c1", [], lambda context: context.provide(Clock, Clock(1))),
        FakePlugin("c2", [], lambda context: context.provide(Clock, Clock(2))),
    )
    assert kernel.start()["c2"] is PluginState.FAILED
    clock = kernel.service(Clock)
    assert clock is not None and clock.now == 1
