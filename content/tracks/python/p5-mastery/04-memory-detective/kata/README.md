# Memory Detective

A sensor service gives the right answers and still gets OOM-killed. `memdiet.py` holds the four
suspects. Fix each one without changing what it returns; the hidden tests measure memory with
`tracemalloc`, switch the cyclic garbage collector off to see what reference counting alone
frees, and watch objects die through `weakref`.

1. **`Reading`** is created millions of times. Give it no per-instance `__dict__` (setting an
   attribute it does not declare must raise `AttributeError`).
2. **`read_readings(path)` and `summarize(path)`.** `read_readings` must really be lazy: it
   yields one `Reading` per non-blank line of a `sensor,ts,value` file while reading the file,
   so a broken line raises `ValueError` only when the iteration reaches it. `summarize` returns
   `Summary(count, mean, maximum)` (all zeros for no readings) and its traced peak must stay
   under 1 MB on a file of 200,000 lines.
3. **`Node`** builds trees with `children` and `parent`. Today a parent and its child point at
   each other, so a dropped tree waits for the cyclic collector. Make the tree freed by
   **reference counting alone**: `node.parent` still returns the parent while it is alive, and
   `None` once it is gone.
4. **`PriceService.price(sku)`** must call `lookup` once per SKU and per service. Today the cache
   is a `functools.lru_cache` on the method: it lives on the class and keeps every service that
   ever called it alive.

And one tool for the next investigation:

5. **`global_names(func)`** returns the set of global and builtin names the function's own
   bytecode loads (`LOAD_GLOBAL`), using the `dis` module. For
   `def f(v): return len(v) + OFFSET` it is `{"len", "OFFSET"}`.

There are 2 tests in `tests/test_visible.py` and 11 hidden ones.
