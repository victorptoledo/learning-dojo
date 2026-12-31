# The Smallest Failure

Practice for *Test Sharpener*. You think of `[3, 1, 2]` when you test a sort. A machine thinks of `[-87, 44, 0, -87, 100, …]` and finds the bug. But who can read such a list? A good **property test** makes it smaller until only the reason is left. Write `Property` for lists of whole numbers.

**`Optional<List<Integer>> counterexample(Predicate<List<Integer>> holds, long seed)`**

1. Try 1,000 random lists, made with `new Random(seed)`: 0 to 20 numbers from -100 to 100, both included. The property must hold for each of them. A predicate that **throws** a `RuntimeException` does not hold.
2. Nothing found: empty.
3. Otherwise **shrink** the first bad list, and return the result.

**`List<Integer> shrink(List<Integer> bad, Predicate<List<Integer>> holds)`** makes the list smaller again and again. A step is allowed only when the smaller list is **still bad**:

- first try to leave out one number, at each place;
- when that does not work anywhere, try to bring one number closer to zero: first `0`, then the half (`n / 2`), then one step closer.

After a step that worked, begin again from the start. Stop when no step works. The result is not always the smallest bad list of all, but every single number in it is needed.

The predicate gets a list that it can change (it may sort it in place): give it a **copy** every time. The same seed must give the same answer.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
