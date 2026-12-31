# The Nearest Hospital

Practice for *Checkpoint 3*. An ambulance service wants a table: for every town, the nearest hospital and the way there in minutes. Write **`Answer[] nearest(int towns, int[][] roads, int[] hospitals)`** in `Hospitals`.

- Towns are numbers from `0` to `towns - 1`. A road is `{a, b, minutes}` and goes in **both** directions. Minutes are never negative.
- `hospitals` are the towns with a hospital, in any order and without repetitions.
- `Answer(hospital, minutes)` is the nearest hospital of a town. When two are equally near, take the one with the **smaller number**. A town without a way to any hospital has `Answer(-1, -1)`.

One Dijkstra search for each town or for each hospital works, and is too slow for a country. **One** search is enough: put all hospitals in the queue at the start, each with 0 minutes and itself as the hospital. Every entry carries its
hospital with it, and the first entry that reaches a town is the answer.

For the tie rule, order the queue by minutes **and then by the number of the hospital**, and compare both when you decide if a new entry is better. Use `long` for minutes: a long way can be too much for an `int`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
