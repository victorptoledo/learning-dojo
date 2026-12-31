# Leak Drill

Practice for *Memory Detective*. `leaks.py` works, and each of its three parts wastes memory. Fix
them without changing what they return.

1. **`Point(x, y)`** is created by the million. Give it no per-instance `__dict__`: setting an
   attribute that it does not declare must raise `AttributeError`. It stays a mutable dataclass
   with `==`.
2. **`longest_line(path)`** returns the length of the longest line without its newline (0 for an
   empty file). It reads the whole file at once. Read it line by line: the traced peak must stay
   under 1 MB on a file of 10 MB.
3. **`Bus`** calls every subscribed object's `notify(message)` when something is published. Today
   its list keeps every listener alive forever. Hold the listeners **weakly**: one that nobody
   else uses is freed at once, and `publish` goes on with the others. `publish` returns how many
   listeners it called, and the listeners are called in the order they subscribed.

The hidden tests measure memory with `tracemalloc` and watch objects die with the cyclic garbage
collector switched off.

Tools: `@dataclass(slots=True)`, iterating over an open file, `weakref.ref` (call it to get the
object, or `None` when it is gone).

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
