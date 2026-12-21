# Generic Stack Without PEP 695

This project supports **Python 3.11**: `pyproject.toml` says `requires-python = ">=3.11"`, and
the dojo runs ruff with target-version `py311`, so syntax from 3.12 on (`class Stack[T]`,
`def f[T]`, the `type` statement) fails the check. Write `stack.py`:

1. `Stack`, generic over the type of its items, declared with `TypeVar` and `Generic`:
   - `push(item)`, `pop()` and `peek()`; `pop` and `peek` on an empty stack raise `IndexError`.
   - `len(stack)` is the number of items, and iterating gives the items **top first**.
   - `Stack.from_items(items)` builds a stack by pushing the items in order, so the last one is on
     top. It returns `Self`, so a subclass's `from_items` returns the subclass.
2. `first_or(items, default)`: the first item of any iterable, or `default` when it is empty.
3. `chunks(items, size)`: a list of tuples of `size` items, the last one possibly shorter, as
   `itertools.batched` (3.12) would give. `chunks([1, 2, 3, 4, 5], 2)` is
   `[(1, 2), (3, 4), (5,)]`. A `size` below 1 raises `ValueError`. Do not use `batched`.

> Tip: `T = TypeVar("T")` at module level, then `class Stack(Generic[T])`.
