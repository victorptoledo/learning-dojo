# The Widest Flame

Practice for *The Investigation*. A profiler stops the program 100 times in a second and writes down where it is: which function, called by which, and so on. Equal lines are added up. The *folded* format has one line for each different stack, with the first caller on the left and the number of samples at the end:

```text
main;handle;to_json 40
main;handle;query;parse 5
main;idle 55
```

Write `flame.py`.

**`read(text) -> Profile`**, a dictionary from the stack (a tuple of names) to its samples. Empty lines are ignored, and the same stack twice is added up. The number is behind the **last** space, because a name can have spaces in it. A line without a whole number that is not negative, or without a stack, is a `ValueError`.

**`functions(profile) -> dict[str, Cost]`** gives `Cost(own, total)` for each function, as a **part** of all samples, from 0 to 1. `own`: the function itself was running, it is the last in the stack. `total`: it was anywhere in the stack. A function that calls itself is in a stack several times, but the stack counts only once. Sorted by `own`, the largest first,
then by name.

**`hottest(profile) -> list[str]`** walks up the picture: begin with all stacks, go to the widest next function (the same width: by name), and stop when the function itself takes at least as much as its widest child. This is the first place to look at.

**`slower(before, after, limit=0.02) -> list[tuple[str, float]]`** compares the `own` parts of two profiles: all functions whose part has grown by at least `limit`, with the difference, the largest first, then by name. Compare **parts**, not samples: the second recording can be twice as long. A missing function has the part 0.

A profile without any samples: `functions` gives an empty dictionary, and `hottest` an empty list.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
