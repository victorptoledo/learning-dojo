# What Python 3.12 Added over 3.11

Python 3.12 (October 2023) receives security fixes until October 2028. The phases teach Python
3.15; this lesson lists what 3.12 added over 3.11, so you know what you can count on in a 3.12
codebase. It relies on the Fundamentals phase.

## Type parameter lists and the type statement (PEP 695)

Generic classes and functions declare their type parameters in brackets, with no `TypeVar` at
module level:

```python
class Stack[T]:
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

def first[T](items: list[T]) -> T:
    return items[0]

def largest[N: (int, float)](values: list[N]) -> N:   # constrained
    return max(values)

type Pair[T] = tuple[T, T]
type Json = dict[str, Json] | list[Json] | str | int | float | bool | None
```

The `type` statement creates a `TypeAliasType` whose value is evaluated only when needed, so an
alias can refer to itself, as `Json` does. `[**P, R]` declares a `ParamSpec` and `[*Ts]` a
`TypeVarTuple`.

## f-strings in the grammar (PEP 701)

f-strings are now parsed by the Python grammar, so an expression inside them can reuse the
enclosing quotes, contain backslashes and span lines with comments:

```python
f"{", ".join(names)}"
f"{"\n".join(lines)}"
```

Errors inside f-strings now point at the exact place.

## Typing

| PEP | Feature |
| --- | --- |
| 698 | `@typing.override`: a type checker reports the method if the parent has no such method |
| 692 | `**kwargs: Unpack[Options]`, where `Options` is a `TypedDict`, types each keyword |

```python
class Options(TypedDict):
    timeout: float
    retries: int

def connect(host: str, **options: Unpack[Options]) -> None: ...
```

## Interpreter

- **Better messages**: `NameError: name 'sys' is not defined. Did you forget to import 'sys'?`,
  and `Did you mean: 'self.name'?` inside methods.
- **Comprehension inlining** (PEP 709): list, dict and set comprehensions no longer create a
  function object each time, up to twice as fast.
- **A GIL per interpreter** (PEP 684) and **low-impact monitoring** (PEP 669) for debuggers and
  profilers. Both matter mostly to tools and C extensions.
- Support for the Linux `perf` profiler.

## Library

- `itertools.batched(iterable, n)`: tuples of `n` items, the last one possibly shorter.
- `pathlib.Path.walk()`, like `os.walk`; `pathlib.Path` can be subclassed.
- `math.sumprod()`, `calendar.Month` and `calendar.Day`, a command line for `sqlite3`
  (`python -m sqlite3`).
- `isinstance()` against runtime-checkable protocols is 2 to 20 times faster.

## Removed and deprecated

3.12 removed `distutils`, `asynchat`, `asyncore`, `imp` and `smtpd`, and `venv` no longer
installs setuptools; invalid escape sequences now give a `SyntaxWarning`, and
`datetime.utcnow()` is deprecated. The upgrade lesson of the Python 3.11 folder covers each.

## Further reading

- [What's New In Python 3.12](https://docs.python.org/3/whatsnew/3.12.html)
- [PEP 695: Type Parameter Syntax](https://peps.python.org/pep-0695/)
- [PEP 701: Syntactic formalization of f-strings](https://peps.python.org/pep-0701/)
