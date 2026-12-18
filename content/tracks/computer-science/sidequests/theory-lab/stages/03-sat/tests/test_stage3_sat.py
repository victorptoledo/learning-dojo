"""Stage 3 contract: SAT, the NP-complete problem: checking, solving with DPLL, and a reduction."""

import itertools

import pytest

from theory import check, color_graph, coloring_to_cnf, dpll, parse_dimacs

DIMACS = """c a small formula
p cnf 3 3
1 -2 0
2 3 0
-1 -3 0
"""


def test_parse_dimacs():
    assert parse_dimacs(DIMACS) == (3, [[1, -2], [2, 3], [-1, -3]])
    assert parse_dimacs("p cnf 2 2\n1 2 0 -1\n-2 0\n") == (2, [[1, 2], [-1, -2]])


@pytest.mark.parametrize(
    "text",
    ["1 2 0\n", "p cnf 2 1\n1 3 0\n", "p cnf 2 2\n1 2 0\n", "p dnf 2 1\n1 0\n"],
)
def test_bad_dimacs(text):
    with pytest.raises(ValueError):
        parse_dimacs(text)


def test_checking_a_certificate():
    _, clauses = parse_dimacs(DIMACS)
    assert check(clauses, {1: True, 2: True, 3: False})
    assert not check(clauses, {1: True, 2: False, 3: False})
    assert not check([[1]], {})


def brute_force(variables, clauses):
    for values in itertools.product([False, True], repeat=variables):
        if check(clauses, dict(enumerate(values, start=1))):
            return True
    return False


FORMULAS = [
    (3, [[1, -2], [2, 3], [-1, -3]]),
    (2, [[1, 2], [-1, 2], [1, -2], [-1, -2]]),
    (4, [[1, 2, 3], [-1, -2], [-2, -3], [-1, -3], [4, -4], [-4, 1]]),
    (5, [[1, -2, 3], [-1, 4], [-3, -4, 5], [-5, 2], [-2, -5], [1, 2, 3, 4, 5]]),
    (3, [[1], [-1, 2], [-2, 3], [-3]]),
]


@pytest.mark.parametrize(("variables", "clauses"), FORMULAS)
def test_dpll_agrees_with_brute_force(variables, clauses):
    result = dpll(clauses)
    assert (result is not None) == brute_force(variables, clauses)
    if result is not None:
        assert check(clauses, result)


def test_unit_propagation_needs_no_guesses():
    stats = {}
    assert dpll([[1], [-1, 2], [-2, 3]], stats) == {1: True, 2: True, 3: True}
    assert stats["decisions"] == 0


def test_pigeonhole_four_pigeons_three_holes_is_unsatisfiable():
    def p(pigeon, hole):
        return pigeon * 3 + hole + 1

    clauses = [[p(i, h) for h in range(3)] for i in range(4)]
    clauses += [
        [-p(i, h), -p(j, h)]
        for h in range(3)
        for i in range(4)
        for j in range(i + 1, 4)
    ]
    stats = {}
    assert dpll(clauses, stats) is None
    assert stats["decisions"] > 0


def test_the_coloring_reduction():
    clauses = coloring_to_cnf([(0, 1)], 2, 2)
    assert sorted(map(sorted, clauses)) == sorted(
        map(sorted, [[1, 2], [-1, -2], [3, 4], [-3, -4], [-1, -3], [-2, -4]])
    )


TRIANGLE = [(0, 1), (1, 2), (0, 2)]
K4 = [(a, b) for a in range(4) for b in range(a + 1, 4)]
PETERSEN = (
    [(i, (i + 1) % 5) for i in range(5)]
    + [(i, i + 5) for i in range(5)]
    + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
)


def valid(edges, coloring, colors):
    return all(coloring[u] != coloring[v] for u, v in edges) and all(
        0 <= c < colors for c in coloring.values()
    )


def test_coloring_graphs():
    assert color_graph(TRIANGLE, 3, 2) is None
    assert valid(TRIANGLE, color_graph(TRIANGLE, 3, 3), 3)
    assert color_graph(K4, 4, 3) is None
    coloring = color_graph(PETERSEN, 10, 3)
    assert coloring is not None and len(coloring) == 10 and valid(PETERSEN, coloring, 3)
