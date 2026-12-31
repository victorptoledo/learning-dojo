# The Shunting Yard

Practice for *Expression Parser*. There you wrote a parser that calls itself. In 1961 Dijkstra found another way: he moved operators like railway cars, with one **stack** as the side track. The result has no parentheses: `2 * (3 + 4)` becomes `2 3 4 + *`. Write `yard.py`.

**`to_rpn(tokens)`** takes a list of strings (numbers, `+ - * / ^`, `(` and `)`) and returns the list in the new order:

- a number goes to the output;
- an operator first sends operators from the stack to the output: those that bind **stronger**, and also those that bind the same when it is **left**-associative. Then it goes on the stack;
- `(` goes on the stack. `)` sends everything to the output up to its `(`, and both parentheses disappear;
- at the end the stack goes to the output.

`^` binds strongest and is **right**-associative (`2 ^ 3 ^ 2` is `2 ^ 9`), then `* /`, then `+ -`. Both pairs are left-associative.

**`evaluate(rpn)`** uses a stack too: numbers go on it, an operator takes two and puts its result back. The one that was pushed first is on the **left** side. Return a `float`.

Raise `ValueError` for parentheses that do not match (in `to_rpn`), an operator that has fewer than two numbers, and an end with not exactly one number on the stack (in `evaluate`). Division by zero stays a `ZeroDivisionError`.

There is no recursion, so ten thousand parentheses inside each other are no problem.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
