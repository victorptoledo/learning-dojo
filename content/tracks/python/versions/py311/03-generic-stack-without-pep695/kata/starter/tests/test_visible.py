from stack import Stack


def test_pop_returns_the_last_pushed_item():
    stack = Stack[int]()
    stack.push(1)
    stack.push(2)
    assert stack.pop() == 2
