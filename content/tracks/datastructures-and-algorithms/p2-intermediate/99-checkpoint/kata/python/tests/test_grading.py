import random
from itertools import pairwise

import pytest
from build_planner import BuildPlanner
from time_limit import time_limit

LIMIT = 5
SIZE = 50_000

type Specs = dict[str, tuple[int, list[str]]]
"""For every task, its duration and its dependencies."""


def planner(specs: Specs) -> BuildPlanner:
    plan = BuildPlanner()
    for name, (duration, dependencies) in specs.items():
        plan.add_task(name, duration, dependencies)
    return plan


def random_specs(rng: random.Random, size: int, acyclic: bool) -> Specs:
    """In an acyclic graph, every task only depends on tasks created before it."""
    names = [f"t{letter}" for letter in "abcdefghi"[:size]]
    rng.shuffle(names)  # the creation order differs from the name order
    specs = [
        (name, (rng.randrange(10), [d for d in others if d != name and rng.randrange(3) == 0]))
        for i, name in enumerate(names)
        for others in [names[:i] if acyclic else names]
    ]
    rng.shuffle(specs)  # a dependency may be added later
    return dict(specs)


# ---- slow references ----


def slow_order(specs: Specs) -> list[str] | None:
    placed: list[str] = []
    while len(placed) < len(specs):
        ready = [
            n for n, (_, deps) in specs.items() if n not in placed and set(deps) <= set(placed)
        ]
        if not ready:
            return None
        placed.append(min(ready))
    return placed


def slow_finish(specs: Specs, name: str) -> int:
    duration, dependencies = specs[name]
    return duration + max((slow_finish(specs, d) for d in dependencies), default=0)


def slow_critical_path(specs: Specs) -> list[str]:
    path, candidates = [], list(specs)
    while candidates:
        latest = max(slow_finish(specs, name) for name in candidates)
        path.insert(0, min(n for n in candidates if slow_finish(specs, n) == latest))
        candidates = specs[path[0]][1]
    return path


def slow_affected(specs: Specs, task: str) -> list[str]:
    found = {task}
    for _ in specs:
        found |= {name for name, (_, deps) in specs.items() if found & set(deps)}
    return sorted(found - {task})


# ---- small random graphs ----


def test_acyclic_graphs_match_the_slow_references():
    rng = random.Random(31)
    for _ in range(300):
        specs = random_specs(rng, rng.randint(1, 9), acyclic=True)
        plan = planner(specs)
        assert plan.order() == slow_order(specs), specs
        assert plan.find_cycle() is None
        for name in specs:
            assert plan.earliest_finish(name) == slow_finish(specs, name), (name, specs)
            assert plan.affected_by(name) == slow_affected(specs, name), (name, specs)
        assert plan.total_time() == max(slow_finish(specs, name) for name in specs)
        assert plan.critical_path() == slow_critical_path(specs), specs


def test_cycles_are_found_and_block_the_other_answers():
    rng = random.Random(32)
    cyclic = 0
    for _ in range(300):
        specs = random_specs(rng, rng.randint(2, 8), acyclic=False)
        plan = planner(specs)
        cycle = plan.find_cycle()
        if slow_order(specs) is not None:
            assert cycle is None, specs
            continue
        cyclic += 1
        assert cycle is not None, specs
        assert len(cycle) >= 3, "a cycle needs at least two tasks"
        assert cycle[0] == cycle[-1], "a cycle starts and ends with the same task"
        assert all(b in specs[a][1] for a, b in pairwise(cycle)), (cycle, specs)
        first = next(iter(specs))
        for ask in (plan.order, plan.total_time, plan.critical_path):
            with pytest.raises(RuntimeError):
                ask()
        with pytest.raises(RuntimeError):
            plan.earliest_finish(first)
        assert plan.affected_by(first) == slow_affected(specs, first), (
            "a cycle does not matter here"
        )
    assert cyclic > 50, "the generator should produce cycles"


def test_bad_input_and_unknown_tasks():
    plan = BuildPlanner()
    for bad in [(" ", 1), ("", 1), ("a", -1), ("a", 1, ["a"])]:
        with pytest.raises(ValueError):
            plan.add_task(*bad)
    assert (plan.order(), plan.total_time(), plan.critical_path()) == ([], 0, [])
    plan.add_task("a", 1, ["b", "b"])
    with pytest.raises(ValueError):
        plan.add_task("a", 1)
    for ask in (plan.order, plan.find_cycle):
        with pytest.raises(RuntimeError):  # b is not known yet
            ask()
    plan.add_task("b", 2)
    assert plan.order() == ["b", "a"], "the answer changes after add_task"
    assert plan.earliest_finish("a") == 3
    for ask in (plan.earliest_finish, plan.affected_by):
        with pytest.raises(ValueError):
            ask("zzz")


# ---- large builds ----


def test_a_long_chain_added_backwards():
    names = [f"t{i:06}" for i in range(SIZE)]
    with time_limit(LIMIT):
        plan = BuildPlanner()
        for i in reversed(range(SIZE)):
            plan.add_task(names[i], 1, names[max(i - 1, 0) : i])
        assert plan.order() == names
        assert plan.find_cycle() is None
        assert plan.earliest_finish(names[-1]) == plan.total_time() == SIZE
        assert plan.critical_path() == names
        assert plan.affected_by(names[0]) == names[1:]


def test_a_long_cycle_does_not_overflow_the_stack():
    with time_limit(LIMIT):
        plan = BuildPlanner()
        for i in range(SIZE):
            plan.add_task(f"t{i}", 1, [f"t{(i + 1) % SIZE}"])
        cycle = plan.find_cycle()
        assert cycle is not None
        assert len(cycle) == SIZE + 1
        with pytest.raises(RuntimeError):
            plan.order()


def test_a_ladder_needs_memoised_finish_times():
    with time_limit(LIMIT):
        plan = BuildPlanner()
        for i in range(SIZE):
            plan.add_task(f"t{i}", i % 3, [f"t{j}" for j in (i - 1, i - 2) if j >= 0])
        expected = sum(i % 3 for i in range(SIZE))
        assert plan.earliest_finish(f"t{SIZE - 1}") == plan.total_time() == expected


def test_a_wide_build_is_ordered_quickly():
    rng = random.Random(33)
    parents = [0, *(rng.randrange(i) for i in range(1, SIZE))]
    with time_limit(LIMIT):
        plan = BuildPlanner()
        for i, parent in enumerate(parents):
            plan.add_task(f"t{i:06}", 5, [f"t{parent:06}"] if i else [])
        position = {int(name[1:]): at for at, name in enumerate(plan.order())}
        assert len(position) == SIZE
        assert all(position[parents[i]] < position[i] for i in range(1, SIZE))
        assert len(plan.affected_by("t000000")) == SIZE - 1
