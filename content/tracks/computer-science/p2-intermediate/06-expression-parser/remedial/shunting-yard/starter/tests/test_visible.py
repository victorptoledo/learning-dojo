from yard import evaluate, to_rpn


def test_parentheses_disappear():
    rpn = to_rpn("2 * ( 3 + 4 )".split())
    assert rpn == "2 3 4 + *".split()
    assert evaluate(rpn) == 14
