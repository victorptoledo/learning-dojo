# Two Choices

Practice for *Hash Ring*. A load balancer must choose a server for each request. "Always the emptiest" sounds best, but ten balancers with slightly old numbers all choose the same one and drown it. Choosing at random is safe, but uneven. The famous middle way: pick **two** at random and take the one with fewer
open requests. Write `TwoChoices`.

- `TwoChoices(List<String> servers, IntUnaryOperator random)`: `random.applyAsInt(n)` gives a number from `0` to `n - 1`. The tests decide what it says.
- `Optional<String> open()` chooses a server and counts one more open request for it:
  - only **healthy** servers take part, in the order of the list. With none of them: empty. With one: that one, without asking `random`;
  - with more, the first pick is `random(n)`. The second one is `random(n - 1)` among the **others**, so the two picks are always different servers;
  - the one with fewer open requests wins. With the same number, the **first** pick wins.
- `void close(String server)` says that a request is done. The count never goes below 0.
- `void healthy(String server, boolean healthy)` switches a server on and off. Its open requests stay counted.
- `int openAt(String server)` returns the number of open requests.

An unknown server throws `IllegalArgumentException`. Many threads use the balancer at once.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
