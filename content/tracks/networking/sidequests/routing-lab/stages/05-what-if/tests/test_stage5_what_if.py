import pytest
from lab import Demand, Failure, load, main, parse, parse_demands, study

TEXT = """
node a b c d
link a b capacity 100
link a c capacity 100
link b d capacity 100
link c d capacity 60
net 10.9.0.0/16 d
net 10.1.0.0/16 a
"""
DEMANDS = "a 10.9.0.1 90  # to d\n\nd 10.1.0.1 20.5\n"


def test_parse_demands():
    topology = parse(TEXT)
    assert parse_demands(DEMANDS, topology) == [Demand("a", "10.9.0.1", 90), Demand("d", "10.1.0.1", 20.5)]


@pytest.mark.parametrize(
    "line",
    ["a 10.0.0.1", "a 10.0.0.1 1 1", "z 10.0.0.1 1", "a 10.0.0 1", "a 10.0.0.1 x", "a 10.0.0.1 0",
     "a 10.0.0.1 -1", "a 10.0.0.1 nan", "a 10.0.0.1 inf"],
)  # fmt: skip
def test_bad_demands(line):
    with pytest.raises(ValueError, match=r"^line 2: "):
        parse_demands(f"a 10.0.0.1 1\n{line}\n", parse(TEXT))


def test_load_is_divided_among_the_hops():
    topology = parse(TEXT)
    loads, lost = load(topology, [Demand("a", "10.9.0.1", 90), Demand("b", "10.9.0.1", 5)])
    assert loads == pytest.approx({("a", "b"): 45, ("a", "c"): 45, ("b", "d"): 50, ("c", "d"): 45})
    assert lost == []


def test_load_with_failures():
    topology = parse(TEXT)
    demands = [Demand("a", "10.9.0.1", 90), Demand("a", "11.0.0.1", 5), Demand("b", "10.9.0.1", 1)]
    loads, lost = load(topology, demands, {"b"})
    assert loads == pytest.approx({("a", "c"): 90, ("c", "d"): 90})
    assert lost == [demands[1]]


def test_traffic_that_does_not_leave_the_node():
    assert load(parse(TEXT), [Demand("d", "10.9.0.1", 90)]) == ({}, [])


def test_paths_of_different_length_that_join_again():
    topology = parse(
        "node a b c d e\nlink a b cost 1\nlink b c cost 1\nlink c d cost 1\nlink a d cost 3\n"
        "link d e cost 1\nnet 10.0.0.0/8 e\n"
    )
    loads, _ = load(topology, [Demand("a", "10.0.0.1", 10)])
    assert loads == pytest.approx(
        {("a", "b"): 5, ("b", "c"): 5, ("c", "d"): 5, ("a", "d"): 5, ("d", "e"): 10}
    )


def test_many_diamonds_in_a_row():
    count, lines = 30, ["node n0"]
    for i in range(count):
        lines += [f"node x{i} y{i} n{i + 1}"]
        lines += [f"link n{i} x{i}", f"link n{i} y{i}", f"link x{i} n{i + 1}", f"link y{i} n{i + 1}"]
    topology = parse("\n".join([*lines, f"net 10.0.0.0/8 n{count}"]))
    loads, _ = load(topology, [Demand("n0", "10.0.0.1", 8)])
    assert len(loads) == 4 * count
    assert set(loads.values()) == {4}


def test_study():
    topology = parse(TEXT)
    first, second = parse_demands(DEMANDS, topology)
    results = study(topology, [first, second])
    assert results == [
        Failure("", (), ()),
        Failure("a", (second,), ()),
        Failure("a-b", (), (("c", "d", 90.0),)),
        Failure("b", (), (("c", "d", 90.0),)),
        Failure("b-d", (), (("c", "d", 90.0),)),
        Failure("d", (first,), ()),
    ]


def test_exactly_full_is_not_overloaded():
    topology = parse("node a b\nlink a b capacity 1\nnet 10.0.0.0/8 b\n")
    demands = [Demand("a", "10.0.0.1", 0.1)] * 10
    assert study(topology, demands)[0] == Failure("", (), ())


def test_what_is_already_wrong_comes_first():
    topology = parse(TEXT)
    results = study(topology, [Demand("a", "10.9.0.1", 130), Demand("a", "12.0.0.1", 1)])
    assert results[0] == Failure("", (Demand("a", "12.0.0.1", 1),), (("c", "d", 65.0),))


def files(tmp_path, topology, demands):
    (tmp_path / "t.txt").write_text(topology)
    (tmp_path / "d.txt").write_text(demands)
    return [str(tmp_path / "t.txt"), str(tmp_path / "d.txt")]


def test_main(tmp_path, capsys):
    assert main(files(tmp_path, TEXT, DEMANDS)) == 1
    assert capsys.readouterr().out == (
        "now: ok\n"
        "without a:\n  lost: d -> 10.1.0.1 (20.5 Mbit/s)\n"
        "without a-b:\n  overloaded: c -> d (90 Mbit/s)\n"
        "without b:\n  overloaded: c -> d (90 Mbit/s)\n"
        "without b-d:\n  overloaded: c -> d (90 Mbit/s)\n"
        "without d:\n  lost: a -> 10.9.0.1 (90 Mbit/s)\n"
    )


def test_main_without_problems(tmp_path, capsys):
    ring = "node a b c\nlink a b\nlink b c\nlink c a\nnet 10.0.0.0/8 b\nnet 10.0.0.0/8 c\n"
    assert main(files(tmp_path, ring, "a 10.0.0.1 500\n")) == 0
    assert capsys.readouterr().out == "now: ok\n"


def test_main_with_bad_files(tmp_path, capsys):
    assert main(files(tmp_path, "node\n", "")) == 2
    assert capsys.readouterr().err.startswith("lab: line 1: ")
    assert main([str(tmp_path / "missing"), str(tmp_path / "d.txt")]) == 2
    assert capsys.readouterr().err.startswith("lab: ")
