# A Fair Share

Practice for *Resilient Gateway*. The provider allows your company a number of tokens **per minute**. All teams share it, and one nightly job can use up everything. Your gateway must divide it. The difficulty: you know the size of an answer only when it is there. So **reserve** first and **settle** later. Write `share.py`:

**`class Shares(limits, now=time.monotonic)`**, where `limits` is a dictionary from the team to its tokens per minute.

- **`reserve(team, input_tokens, max_output) -> Ticket`** counts the input and the largest possible output. When this fits into what the team has left in this minute, it returns a `Ticket`. Otherwise it raises `TryLater`, with `seconds`: how long until enough old use is gone, when nothing else happens. A request that is larger than the whole
  limit never fits: `ValueError`. An unknown team: `KeyError`.
- **`settle(ticket, output_tokens)`**: the answer is there, and it was shorter. From now on only the input and the real output count, still at the **time of the reservation**. The same ticket a second time: `ValueError`.
- **`cancel(ticket)`**: the request has failed. It counts nothing any more.
- **`left(team) -> int`**: what the team can still use now.

"Per minute" is a **sliding window**: a reservation counts for 60 seconds, and exactly after 60 it is gone, settled or not. A full minute on the clock would let somebody use the double amount around `9:00:00`.

For `seconds`, go through the reservations of the team, the oldest first, and find the one with which enough is free.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
