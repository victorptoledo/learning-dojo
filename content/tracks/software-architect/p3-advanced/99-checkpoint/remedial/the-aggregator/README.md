# Three Offers, One Answer

Practice for *Trip Booking Saga*. A customer asks for a price, and you ask three shops. Their answers come back as messages: in any order, late, twice, or never. The **aggregator** is the pattern that turns many messages into one. Write `Offers(Duration patience, Clock clock, Consumer<Best> out)`.

| Method | What it does |
| --- | --- |
| `void ask(String request, Set<String> shops)` | we wait for the answers of these shops from now on. The same request again changes nothing |
| `void answer(String request, String shop, long cents)` | a price. A **negative** one means: we do not have it |
| `void tick()` | somebody calls this again and again. It ends the requests whose time is over |
| `int waiting()` | how many requests are open |

When all shops have answered, or at a `tick` after `patience` (exactly then is over), `out` gets **one** `Best(request, shop, cents, answered, asked)`:

- the shop with the lowest price; with the same price the first name. Without any price, `shop` is `null` and `cents` is `-1`;
- `answered` is the number of shops that answered (also with "we do not have it"), and `asked` is how many we asked.

What messages do in real life:

- **Twice**: only the first answer of a shop counts.
- **Too late**: the request is over. Ignore the answer. It must never open the request again, and so must no second `ask`.
- **Too early**: an answer can overtake the question. Keep it until the `ask` comes. When `ask` never comes, forget it after `patience`, at a `tick`.
- An answer from a shop that nobody asked does not count.
- An answer that comes after `patience`, but before the `tick`, still counts: the request is not over yet.

A `tick` that ends several requests gives them to `out` in the order in which they were asked. When `out` throws an exception, this request is still over: it is never sent twice.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
