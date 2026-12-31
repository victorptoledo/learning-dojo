# Cast a Vote

Practice for *Fenced Lease*. In **Raft** the servers of a cluster choose a leader. Time is cut into numbered **terms**. The whole safety of the election is in how one server answers a request for its vote. Write `Voter`, one server, and two small functions about majorities.

**`Voter(int term, String votedFor, long lastTerm, long lastIndex)`** is what the server has on its disk: its term, for whom it voted in it (or `null`), and the term and the index of the last entry in its log. `boolean ask(Request request)` answers a candidate, with these rules in this order:

1. A request with an **older** term: no.
2. A request with a **newer** term: the server moves to this term and has not voted in it yet. This happens also when the answer is no in the end.
3. It already voted for somebody **else** in this term: no. The same candidate asks again (the answer was lost): yes.
4. The candidate's log must be at least as **up to date** as its own: a larger last term wins; with the same last term, the larger or same last index is enough. Otherwise: no.
5. Yes, and it remembers for whom.

`term()` and `votedFor()` show what has to be on the disk **before** the answer goes out.

**`Majority`**:

- `static boolean elected(int votes, int servers)`: more than half of all servers, also of those that are down;
- `static long committed(List<Long> matchIndexes)`: a leader knows for every server (itself included) up to which index the logs are the same. The highest index that a majority has.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
