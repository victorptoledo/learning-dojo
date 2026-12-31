"""Expressions without parentheses, with the shunting-yard algorithm."""

import operator

STRENGTH = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}
RIGHT = {"^"}
WORK = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "^": operator.pow,
}


def _goes_first(waiting: str, new: str) -> bool:
    if waiting == "(":
        return False
    if STRENGTH[waiting] == STRENGTH[new]:
        return new not in RIGHT
    return STRENGTH[waiting] > STRENGTH[new]


def to_rpn(tokens: list[str]) -> list[str]:
    output: list[str] = []
    stack: list[str] = []
    for token in tokens:
        if token in STRENGTH:
            while stack and _goes_first(stack[-1], token):
                output.append(stack.pop())
            stack.append(token)
        elif token == "(":
            stack.append(token)
        elif token == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError("a ) without its (")
            stack.pop()
        else:
            output.append(token)
    if "(" in stack:
        raise ValueError("a ( without its )")
    return output + stack[::-1]


def evaluate(rpn: list[str]) -> float:
    stack: list[float] = []
    for token in rpn:
        if token in WORK:
            if len(stack) < 2:
                raise ValueError(f"{token} needs two numbers")
            right, left = stack.pop(), stack.pop()
            stack.append(WORK[token](left, right))
        else:
            stack.append(float(token))
    if len(stack) != 1:
        raise ValueError(f"{len(stack)} numbers are left")
    return stack[0]
