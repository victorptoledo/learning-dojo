import gc
import random
import tracemalloc
import weakref

import pytest

from memdiet import Node, PriceService, Reading, Summary, global_names, read_readings, summarize

OFFSET = 3


def write_readings(path, count):
    rng = random.Random(7)
    with path.open("w", encoding="utf-8") as out:
        for i in range(count):
            out.write(f"sensor-{i % 50},{1_700_000_000 + i},{rng.uniform(-40, 60):.3f}\n")
            if i % 1000 == 0:
                out.write("\n")
    return path


# ---- Reading -------------------------------------------------------------------------


def test_readings_use_slots_and_refuse_new_attributes():
    reading = Reading("t1", 1, 2.5)
    assert not hasattr(reading, "__dict__")
    assert (reading.sensor, reading.ts, reading.value) == ("t1", 1, 2.5)
    with pytest.raises(AttributeError):
        reading.unit = "C"


# ---- streaming -----------------------------------------------------------------------


def test_summarize_is_right(tmp_path):
    path = tmp_path / "r.csv"
    path.write_text("a,1,2.0\n\nb,2,-1.0\na,3,5.0\n", encoding="utf-8")
    assert summarize(path) == Summary(3, 2.0, 5.0)
    empty = tmp_path / "e.csv"
    empty.write_text("\n", encoding="utf-8")
    assert summarize(empty) == Summary(0, 0.0, 0.0)


def test_read_readings_is_lazy(tmp_path):
    path = tmp_path / "r.csv"
    path.write_text("a,1,2.0\nthis line is broken\n", encoding="utf-8")
    readings = read_readings(path)
    first = next(readings)
    assert (first.sensor, first.ts, first.value) == ("a", 1, 2.0)
    with pytest.raises(ValueError):
        next(readings)


def test_summarize_runs_in_constant_memory(tmp_path):
    path = write_readings(tmp_path / "big.csv", 200_000)
    tracemalloc.start()
    try:
        summary = summarize(path)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert summary.count == 200_000
    assert peak < 1_000_000, f"peak {peak:,} bytes while summarising; the file is read whole somewhere"


# ---- Node ----------------------------------------------------------------------------


def test_a_tree_is_freed_by_reference_counting_alone():
    gc.collect()
    gc.disable()
    try:
        root = Node("root")
        child = Node("child", root)
        Node("grandchild", child)
        child_ref = weakref.ref(child)
        root_ref = weakref.ref(root)
        del child
        assert child_ref() is not None, "the root still holds its child"
        del root
        assert root_ref() is None, "the root is kept alive by a reference cycle"
        assert child_ref() is None
    finally:
        gc.enable()


def test_a_child_outliving_its_parent_has_no_parent():
    root = Node("root")
    child = Node("child", root)
    assert child.parent is root
    assert root.children == [child]
    del root
    gc.collect()
    assert child.parent is None
    assert child.path() == "child"


# ---- PriceService --------------------------------------------------------------------


def test_prices_are_looked_up_once_per_sku():
    calls = []

    def lookup(sku):
        calls.append(sku)
        return len(sku) * 100

    service = PriceService(lookup)
    assert [service.price("ab"), service.price("abc"), service.price("ab")] == [200, 300, 200]
    assert calls == ["ab", "abc"]


def test_each_service_has_its_own_cache():
    one = PriceService(lambda sku: 1)
    two = PriceService(lambda sku: 2)
    assert (one.price("x"), two.price("x")) == (1, 2)


def test_a_dropped_service_is_freed_with_its_cache():
    service = PriceService(lambda sku: 42)
    service.price("sku-1")
    ref = weakref.ref(service)
    del service
    gc.collect()
    assert ref() is None, "something global still holds the service (and every price it cached)"


# ---- global_names ---------------------------------------------------------------------


def uses_globals(values):
    total = sum(values) + OFFSET
    return len(values), total, random.random()


def uses_none():
    local = 1
    return local + 1


def test_global_names_reads_the_bytecode():
    assert global_names(uses_globals) == {"sum", "OFFSET", "len", "random"}
    assert global_names(uses_none) == set()
    assert global_names(lambda: print(OFFSET)) == {"print", "OFFSET"}
