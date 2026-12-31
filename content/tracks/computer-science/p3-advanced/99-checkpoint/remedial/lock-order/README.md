# Lock Order

Practice for *Checkpoint 3*. Two threads hold one lock each and want the other one: nobody goes on, forever. Write two tools against that in `locks.py`: one for a program that hangs **now**, and one for a program that **could** hang.

**`deadlocked(holds, waits)`** looks at one moment. `holds` says who has which lock: `{"A": "t1", "B": "t2"}`. `waits` says which lock a thread is waiting for: `{"t1": "B", "t2": "A"}`. Return the sorted list of the threads that will never go on: those in a circle, **and** those who wait for one of them, directly or
through others. A lock that nobody holds is free, so its waiter goes on.

**`risky(programs)`** looks at the code before it runs. Each program is a list of locks in the order in which a thread takes them; it keeps them all until its end. If one program takes `A` before `B` and another one takes `B` before `A`, they can meet in the middle. Three programs can do this in a circle too: `A B`, `B C`,
`C A`. Return `True` when some circle exists, also when it takes only two of the programs. Several threads can run the same program.

**`safe_order(programs)`** repairs it: if there is no circle, return one order of all locks that every program already follows. When several are possible, take the one that is first in the alphabet. If there is a circle, raise `ValueError`.

This is a topological sort, and the rule that you can take home: when all threads take their locks in the same order, a deadlock cannot happen.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
