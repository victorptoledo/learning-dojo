# Always Together

Practice for *Car Rental*. Where do you cut a monolith? The picture of the packages says one thing, and the **history** says another. When `cart` and `prices` change in the same commit again and again, two services would need two pull requests and two releases every time. Ask git before you cut. Write `History(List<Set<String>> commits, int
largest)`. Each commit is the set of the modules that it touched.

A commit with more than `largest` modules says nothing: somebody has formatted everything. Leave it out **completely**.

- **`int together(String a, String b)`**: in how many commits both changed.
- **`double coupling(String a, String b)`**: `together`, divided by the number of commits of the module with **fewer** commits. So `1.0` means: the smaller one never changed alone. A module without commits: `0`.
- **`List<Pair> pairs(int atLeast, double from)`**: all pairs with at least `atLeast` common commits (one time is no pattern) and with a coupling of `from` or more. `Pair(first, second, coupling)`, with the names of a pair in the order of the alphabet. The strongest pair is first, and with the same coupling the first names decide, then the second ones.
- **`List<Set<String>> services(int atLeast, double from)`**: a proposal. Modules in one of these pairs belong into one service, and that goes on from pair to pair. All other modules are alone. Each set is sorted. The largest service is first, the same size by the first name.

It is only a proposal: numbers cannot see **why** two things change together.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
