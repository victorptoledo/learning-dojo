# Memory Detective

The CPython lesson explained reference counts, the cycle collector, `__slots__`, bytecode and
`tracemalloc`. Here they become tools for a real investigation: four ways a correct Python
service runs out of memory (per-instance dicts, a "lazy" function that is not, a reference
cycle and a method cache that never lets go), each checked by a test that measures memory or
watches an object die, plus a small helper that reads bytecode with `dis`. Press **Enter** to
create the kata folder and open it.
