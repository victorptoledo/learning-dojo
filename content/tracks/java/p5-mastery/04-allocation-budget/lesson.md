# Allocation Budget

Performance work on the JVM starts with measurement, and this kata hands you the measurement a
profiler would give you: one class that turns every input line into garbage and one that keeps
objects reachable forever. You fix both against tests that read the thread's allocated bytes
and watch the garbage collector clear weak references, the two signals behind "the GC runs too
often" and "the heap only grows". Press **Enter** to create the kata folder and open it.
