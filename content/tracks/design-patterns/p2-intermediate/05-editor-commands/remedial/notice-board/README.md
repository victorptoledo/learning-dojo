# The Notice Board

Practice for *Editor Commands*. That kata was about **command**. This one is about its neighbour in the lesson, **observer**. A club has a board: members subscribe to a topic and hear about each new notice. Write `NoticeBoard`.

| Method | What it does |
| --- | --- |
| `Subscription subscribe(String topic, Consumer<String> member)` | from now on the member gets the notices of the topic |
| `int publish(String topic, String notice)` | gives the notice to all members of the topic, in the order in which they subscribed, and returns how many got it without an exception |
| `List<Exception> problems()` | the exceptions of the members, the first one first (a copy) |

`Subscription.cancel()` ends **this** subscription. Calling it twice does no harm. The same member can subscribe twice; then it hears everything twice and has two subscriptions.

Three rules make the difference between a toy and a useful board:

- **A member that throws** does not stop the others. The board writes the exception down and goes on.
- **A member can cancel or subscribe while it gets a notice.** No `ConcurrentModificationException`: a notice goes to the members that were subscribed when `publish` began. A member that was canceled during the same `publish`, before its turn, still gets it.
- The board knows the members only as `Consumer`s, and a topic that nobody reads is not an error.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
