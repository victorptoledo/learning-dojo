"""Stage 4 contract: a model checker that tries every interleaving of small threads."""

from theory import explore


def step(label, action=None, guard=None):
    return (label, guard, action)


def read(var, reg):
    return step(f"read {var}", lambda sh, lo: lo.__setitem__(reg, sh[var]))


def write_inc(var, reg):
    return step(f"write {var}", lambda sh, lo: sh.__setitem__(var, lo[reg] + 1))


def lock(name):
    return step(
        f"lock {name}",
        lambda sh, lo: sh.__setitem__(name, True),
        lambda sh, lo: not sh[name],
    )


def unlock(name):
    return step(f"unlock {name}", lambda sh, lo: sh.__setitem__(name, False))


def test_one_thread_has_one_outcome():
    report = explore([[read("x", "r"), write_inc("x", "r")]], {"x": 0})
    assert report.finals == {(("x", 1),)}
    assert report.deadlock is None
    assert report.states == 3


def test_a_lost_update():
    thread = [read("x", "r"), write_inc("x", "r")]
    report = explore([thread, thread], {"x": 0})
    assert report.finals == {(("x", 1),), (("x", 2),)}


def test_a_lock_makes_the_increment_atomic():
    thread = [lock("m"), read("x", "r"), write_inc("x", "r"), unlock("m")]
    report = explore([thread, thread, thread], {"x": 0, "m": False})
    assert report.finals == {(("m", False), ("x", 3))}
    assert report.deadlock is None


def test_two_locks_taken_in_opposite_orders_deadlock():
    t0 = [lock("a"), lock("b"), unlock("b"), unlock("a")]
    t1 = [lock("b"), lock("a"), unlock("a"), unlock("b")]
    report = explore([t0, t1], {"a": False, "b": False})
    assert report.deadlock == [(0, "lock a"), (1, "lock b")]
    assert report.finals == {(("a", False), ("b", False))}


def critical(pcs, at):
    return [pc == at for pc in pcs]


def naive(me, other):
    """Wait until the other flag is down, then raise ours: the check and the set are two steps."""
    return [
        step("wait", guard=lambda sh, lo: not sh[f"flag{other}"]),
        step("raise", lambda sh, lo: sh.__setitem__(f"flag{me}", True)),
        step("critical"),
        step("lower", lambda sh, lo: sh.__setitem__(f"flag{me}", False)),
    ]


def peterson(me, other):
    return [
        step("raise", lambda sh, lo: sh.__setitem__(f"flag{me}", True)),
        step("turn", lambda sh, lo: sh.__setitem__("turn", other)),
        step("wait", guard=lambda sh, lo: not sh[f"flag{other}"] or sh["turn"] == me),
        step("critical"),
        step("lower", lambda sh, lo: sh.__setitem__(f"flag{me}", False)),
    ]


def test_naive_flags_break_mutual_exclusion():
    def exclusive(sh, pcs):
        return not (pcs[0] == 2 and pcs[1] == 2)

    report = explore(
        [naive(0, 1), naive(1, 0)],
        {"flag0": False, "flag1": False},
        invariant=exclusive,
    )
    assert report.violation == [(0, "wait"), (1, "wait"), (0, "raise"), (1, "raise")]


def test_peterson_keeps_mutual_exclusion_and_never_deadlocks():
    def exclusive(sh, pcs):
        return not (pcs[0] == 3 and pcs[1] == 3)

    report = explore(
        [peterson(0, 1), peterson(1, 0)],
        {"flag0": False, "flag1": False, "turn": 0},
        invariant=exclusive,
    )
    assert report.violation is None
    assert report.deadlock is None
    assert len(report.finals) == 2


def test_states_are_counted_once():
    thread = [step("a"), step("b")]
    assert explore([thread, thread], {}).states == 9
