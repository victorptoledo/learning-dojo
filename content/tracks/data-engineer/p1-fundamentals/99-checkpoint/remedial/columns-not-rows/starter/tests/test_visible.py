import io

from colfile import encode, read, write


def test_there_and_back():
    assert encode(["north"] * 50) == {"kind": "runs", "values": ["north"], "lengths": [50]}
    file = io.BytesIO()
    write(file, {"shop": ["007", "007"], "cents": [5, None]})
    assert read(file) == {"shop": ["007", "007"], "cents": [5, None]}
