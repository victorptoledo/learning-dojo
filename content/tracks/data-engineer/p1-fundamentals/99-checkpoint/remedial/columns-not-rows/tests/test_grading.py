import io
import json

import pytest
from colfile import decode, encode, read, row_count, write


class Watched(io.BytesIO):
    """Remembers which bytes somebody has read."""

    def __init__(self, data):
        super().__init__(data)
        self.seen = set()

    def read(self, size=-1):
        start = self.tell()
        data = super().read(size)
        self.seen.update(range(start, start + len(data)))
        return data


def file_with(table):
    file = io.BytesIO()
    write(file, table)
    return file


def test_the_smallest_way():
    assert encode([1, 2, 3]) == {"kind": "plain", "values": [1, 2, 3]}
    assert encode([]) == {"kind": "plain", "values": []}
    towns = ["Amsterdam", "Barcelona"] * 20
    assert encode(towns) == {"kind": "dict", "values": ["Amsterdam", "Barcelona"], "places": [0, 1] * 20}
    assert encode([None] * 30 + ["x"] * 30) == {"kind": "runs", "values": [None, "x"], "lengths": [30, 30]}


def test_one_and_true_are_different():
    values = [1, True, 1.0, "1", 0, False, None, -0.0, 0.0] * 9
    again = decode(json.loads(json.dumps(encode(values))))
    assert [repr(v) for v in again] == [repr(v) for v in values]
    runs = [1] * 30 + [True] * 30 + [1.0] * 30
    assert encode(runs)["lengths"] == [30, 30, 30]
    assert [type(v) for v in decode(encode(runs))] == [type(v) for v in runs]


def test_decoding_each_kind():
    assert decode({"kind": "plain", "values": [1]}) == [1]
    assert decode({"kind": "runs", "values": ["a", "b"], "lengths": [2, 1]}) == ["a", "a", "b"]
    assert decode({"kind": "dict", "values": ["a", "b"], "places": [1, 0, 1]}) == ["b", "a", "b"]


def test_the_bytes_of_the_file():
    data = file_with({"ü": [1, 2], "b": ["é", "x"]}).getvalue()
    assert data[:4] == data[-4:] == b"COL1"
    size = int.from_bytes(data[-8:-4], "big")
    footer = json.loads(data[-8 - size : -8])
    assert footer["rows"] == 2
    assert list(footer["columns"]) == ["ü", "b"]
    offset, length = footer["columns"]["b"]
    assert json.loads(data[offset : offset + length]) == {"kind": "plain", "values": ["é", "x"]}
    assert footer["columns"]["ü"][0] == 4


def test_reading_only_what_is_needed():
    data = file_with({"a": list(range(1000)), "b": [7] * 1000, "c": list(range(1000))}).getvalue()
    file = Watched(data)
    assert read(file, ["b"]) == {"b": [7] * 1000}
    assert len(file.seen) < 300
    file = Watched(data)
    assert row_count(file) == 1000
    assert len(file.seen) < 200


def test_the_order_of_the_columns():
    file = file_with({"a": [1], "b": [2], "c": [3]})
    assert list(read(file, ["c", "a"])) == ["c", "a"]
    assert list(read(file)) == ["a", "b", "c"]
    assert read(file, []) == {}
    with pytest.raises(KeyError):
        read(file, ["d"])


def test_what_is_wrong():
    with pytest.raises(ValueError):
        write(io.BytesIO(), {"a": [1], "b": []})
    good = file_with({"a": [1]}).getvalue()
    for data in [b"", b"COL1", good[:-1], b"X" + good[1:], good + b"\n"]:
        with pytest.raises(ValueError):
            read(io.BytesIO(data))


def test_tables_without_rows_or_columns():
    assert row_count(file_with({})) == 0
    assert read(file_with({})) == {}
    assert read(file_with({"a": []})) == {"a": []}
