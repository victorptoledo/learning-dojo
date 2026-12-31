import pytest
from flame import Cost, functions, hottest, read, slower


def test_reading():
    assert read("a;b 3\n\n  a 1  \na;b 4\nstd::map<int, int>;x y 5") == {("a", "b"): 7, ("a",): 1, ("std::map<int, int>", "x y"): 5}
    assert read("") == {}


@pytest.mark.parametrize("line", ["a;b", "a;b x", "5", "a -5", "a 1.5", "a ٣"])
def test_bad_lines(line):
    with pytest.raises(ValueError):
        read(f"a 1\n{line}")


def test_own_and_total():
    costs = functions(read("m;a;b 1\nm;b 2\nm;c 5\nm 2"))
    assert list(costs.items()) == [("c", Cost(0.5, 0.5)), ("b", Cost(0.3, 0.3)), ("m", Cost(0.2, 1.0)), ("a", Cost(0.0, 0.1))]


def test_a_function_that_calls_itself():
    costs = functions(read("m;walk;walk;walk 6\nm;walk;read;walk 2\nm;walk;read 2"))
    assert costs["walk"] == Cost(0.8, 1.0)
    assert costs["read"] == Cost(0.2, 0.4)


@pytest.mark.parametrize(
    ("text", "path"),
    [
        ("m;a 10\nm;b 9\nm;b;c 9", ["m", "b"]),
        ("m;a;x 5\nm;a;y 5\nm;b 9", ["m", "a", "x"]),
        ("m 10\nm;a 10", ["m"]),
        ("m 10\nm;a 11", ["m", "a"]),
        ("a 1\nb 1", ["a"]),
        ("one;x 3\ntwo;x 4", ["two", "x"]),
        ("m;f;f;f 5\nm;f 1", ["m", "f", "f", "f"]),
        ("", []),
        ("a;b 0", []),
    ],
)
def test_the_way_up(text, path):
    assert hottest(read(text)) == path


def test_two_recordings():
    before = read("m;json 10\nm;sql 70\nm;gone 20")
    after = read("m;json 100\nm;sql 70\nm;new 24\nm;tiny 2\nm;gone 4")
    found = slower(before, after)
    assert [name for name, _ in found] == ["json", "new"]
    assert [change for _, change in found] == pytest.approx([0.4, 0.12])
    assert [name for name, _ in slower(before, after, limit=0.005)] == ["json", "new", "tiny"]


def test_twice_as_long_is_not_slower():
    profile = read("m;a 10\nm;b 30")
    assert slower(profile, {stack: samples * 2 for stack, samples in profile.items()}) == []


def test_empty_profiles():
    assert functions({}) == {}
    assert functions({("a",): 0}) == {}
    assert slower({}, read("a 1")) == [("a", 1.0)]
    assert slower(read("a 1"), {}) == []
