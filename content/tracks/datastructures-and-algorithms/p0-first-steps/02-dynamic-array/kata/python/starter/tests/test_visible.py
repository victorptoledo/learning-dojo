from dynamic_array import DynamicArray


def test_appends_and_reads_back():
    letters = DynamicArray[str]()
    letters.append("a")
    letters.append("b")
    assert len(letters) == 2
    assert letters[1] == "b"


def test_doubles_when_full():
    numbers = DynamicArray[int]()
    assert numbers.capacity == 4
    for i in range(5):
        numbers.append(i)
    assert numbers.capacity == 8
