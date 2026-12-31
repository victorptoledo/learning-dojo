# Raffle Drum

Practice for *LRU Cache*. A drum holds the names in a raffle. Write `RaffleDrum<K, Hash>` in
`drum.hpp`.

| Member | Does |
| --- | --- |
| `enter(key)` | Adds the key; `false` when it is already in the drum |
| `withdraw(key)` | Removes the key; `false` when it is not there |
| `contains(key) const` | Whether the key is in the drum |
| `at(index) const` | The key at a position from 0 to `size() - 1`; `std::out_of_range` otherwise. The order is up to you, but every key has exactly one position |
| `draw(ticket)` | Removes and returns the key at `ticket % size()`; nothing when the drum is empty |

**Every operation must be O(1) on average.** A hidden test makes 600,000 calls on a drum of 100,000
keys and fails after 4 seconds.

Neither container does it alone. A `std::vector` reaches any position at once, but erasing from the
middle moves everything after it. A `std::unordered_map` finds a key at once, but has no positions. So
keep the keys in a vector and, in the map, the position of each key.

To remove from the middle in O(1), move the **last** key into the hole, update **its** position, and
`pop_back()`. Check the case in which the key you remove is the last one.

> [!WARNING]
> `drum.withdraw(drum.at(0))` passes a reference to a key inside your own vector. After you overwrite
> that place, the reference shows another key: do not read `key` after that.

It must work with a custom hash, `RaffleDrum<Ticket, TicketHash>`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
