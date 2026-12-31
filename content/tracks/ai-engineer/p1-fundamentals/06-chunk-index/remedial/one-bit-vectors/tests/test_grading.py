import random

import pytest
from bits import BitIndex, cosine, distance, recall, to_bits


def test_bits_and_distances():
    assert to_bits([]) == 0
    assert to_bits([0.0, 1e-9, -3.0, 4.0]) == 0b1010
    assert distance(0b1010, 0b1010) == 0
    assert distance(0b1111, 0) == 4
    assert to_bits([1.0] * 200).bit_count() == 200


def test_cosine():
    assert cosine([1.0, 0.0], [5.0, 0.0]) == pytest.approx(1)
    assert cosine([1.0, 1.0], [-1.0, -1.0]) == pytest.approx(-1)
    assert cosine([0.0, 0.0], [1.0, 1.0]) == 0.0


def test_candidates_by_bits_and_then_exact():
    index = BitIndex(3)
    index.add("same bits, far", [0.1, 0.1, 9.0])
    index.add("one bit off, near", [1.0, 1.0, -0.01])
    index.add("opposite", [-1.0, -1.0, -1.0])
    query = [1.0, 1.0, 0.01]
    assert [key for key, _ in index.search(query, k=1, more=1)] == ["same bits, far"]
    assert index.vector_reads == 1
    [(key, score)] = index.search(query, k=1, more=2)
    assert key == "one bit off, near"
    assert score == pytest.approx(cosine(query, [1.0, 1.0, -0.01]))
    assert index.vector_reads == 3
    assert len(index.search(query, k=9)) == 3
    assert index.vector_reads == 6


def test_ties_go_by_key():
    index = BitIndex(1)
    for key in ["c", "a", "b", "d"]:
        index.add(key, [1.0])
    assert [key for key, _ in index.search([1.0], k=2, more=1)] == ["a", "b"]
    assert [key for key, _ in index.search([1.0], k=3)] == ["a", "b", "c"]


def test_replacing_and_wrong_sizes():
    index = BitIndex(2)
    vector = [1.0, 1.0]
    index.add("a", vector)
    index.add("a", [-1.0, -1.0])
    assert index.search([1.0, 1.0], k=5) == [("a", pytest.approx(-1))]
    with pytest.raises(ValueError):
        index.add("b", [1.0])
    with pytest.raises(ValueError):
        index.search([1.0, 2.0, 3.0], k=1)
    assert BitIndex(2).search([1.0, 1.0], k=3) == []


def test_recall():
    assert recall(["a", "b"], ["b", "c"]) == 0.5
    assert recall(["c", "b", "x"], ["b", "c"]) == 1.0
    assert recall([], ["b"]) == 0.0
    assert recall(["a"], []) == 1.0


def test_more_candidates_find_more():
    rng = random.Random(7)
    index = BitIndex(64)
    vectors = {f"v{i}": [rng.gauss(0, 1) for _ in range(64)] for i in range(1000)}
    for key, vector in vectors.items():
        index.add(key, vector)

    def average(more: int) -> float:
        total = 0.0
        for i in range(20):
            query = [x + rng.gauss(0, 1) for x in vectors[f"v{i}"]]
            truth = sorted(vectors, key=lambda key: -cosine(query, vectors[key]))[:5]
            total += recall([key for key, _ in index.search(query, 5, more)], truth)
        return total / 20

    few, many = average(1), average(30)
    assert many > 0.75
    assert few < many
