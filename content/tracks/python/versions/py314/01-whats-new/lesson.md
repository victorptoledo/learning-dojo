# What Python 3.14 Added over 3.13

Python 3.14 (October 2025) receives bug fixes until October 2027 and security fixes until
October 2030. The phases teach Python 3.15; this lesson lists what 3.14 added over 3.13, so you
know what you can count on in a 3.14 codebase. It relies on the Fundamentals phase.

## Template strings (PEP 750)

A `t` prefix makes a `Template` instead of a `str`: the literal parts and the interpolated values
stay apart until a function decides how to join them.

```python
from html import escape
from string.templatelib import Interpolation, Template

def html(template: Template) -> str:
    parts = []
    for part in template:
        if isinstance(part, Interpolation):
            parts.append(escape(str(part.value)))
        else:
            parts.append(part)
    return "".join(parts)

name = "<script>"
html(t"<p>Hello, {name}</p>")   # '<p>Hello, &lt;script&gt;</p>'
```

The same idea makes SQL, shell commands and log messages safe: the library, not the caller,
handles each value.

## Deferred annotations (PEPs 649 and 749)

Annotations are evaluated only when something reads them. A class can name itself, or a class
defined later, without quotes, and defining annotated functions costs less.
`annotationlib.get_annotations(obj, format=Format.FORWARDREF)` reads them even when a name is
not defined yet.

## Smaller syntax changes

- `except TimeoutError, ConnectionError:` without brackets, when there is no `as` (PEP 758).
- `return`, `break` or `continue` that leave a `finally` block give a `SyntaxWarning` (PEP 765).

## Concurrency

- **Free threading is supported** (PEP 779). The build without the GIL is no longer
  experimental, and single-threaded code runs about 5% to 10% slower on it.
- **Subinterpreters in the standard library** (PEP 734): `concurrent.interpreters` and
  `concurrent.futures.InterpreterPoolExecutor` run code in isolated interpreters of the same
  process, each with its own GIL.
- **asyncio introspection**: `python -m asyncio ps PID` and `pstree PID` show the tasks of a
  running program and what each one awaits.

## Debugging and the interpreter

- `python -m pdb -p PID` attaches the debugger to a running process (PEP 768,
  `sys.remote_exec`).
- Syntax highlighting in the interactive shell, and colour in several command-line tools.
- An incremental garbage collector, and a new tail-calling interpreter for builds with recent
  Clang.

## Library

- `compression.zstd` (PEP 784): Zstandard compression.
- `pathlib.Path.copy()`, `copy_into()`, `move()` and `move_into()`.
- `uuid.uuid7()` (sortable by time), `uuid6()` and `uuid8()`.
- `map(..., strict=True)`, like `zip`; max-heap functions in `heapq` (`heappush_max` and others).

## Defaults that changed

On Linux, `multiprocessing` starts workers with `forkserver` instead of `fork`, and
`asyncio.get_event_loop()` no longer creates a loop. The upgrade lesson of the Python 3.13
folder covers each.

## Further reading

- [What's new in Python 3.14](https://docs.python.org/3/whatsnew/3.14.html)
- [PEP 750: Template Strings](https://peps.python.org/pep-0750/)
- [annotationlib](https://docs.python.org/3/library/annotationlib.html)
