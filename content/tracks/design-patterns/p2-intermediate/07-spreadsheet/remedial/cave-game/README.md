# The Cave Game

Practice for *Spreadsheet*. Three small patterns in one small game. Write `Room` and `CaveGame`.

**Flyweight: `Room.of(String name)`.** The cave has a million places, but only a few kinds of rooms. `Room.of("tunnel")` always gives the **same object** for the same name, so all places share it. The constructor is private.

**Memento: `save()` and `restore(Save)`.** A `CaveGame` starts in one room with 0 coins. `enter(Room room)` adds the room to the way, `collect(int coins)` adds coins. `Save save()` takes a picture of the game, and `restore(save)` brings the game back to it.

- `CaveGame.Save` is **opaque**: it has no public methods, so nobody outside can read the coins in it or make a false one. Its constructor is private.
- A save never changes, no matter how the game goes on. The same save can be restored many times.
- A save of another game throws `IllegalArgumentException`.

**Iterator: a game is `Iterable<Room>`.** `for (Room room : game)` goes back to the start: the current room first, then the one before, and so on. The iterator shows the way as it was when the loop **began**, also when the game goes on during the loop. `remove()` is not supported, and `next()` at the end throws
`NoSuchElementException`.

A linked list of steps, where each step knows the one before it, gives you all of this almost for free: a save only needs the last step, and nothing is ever copied.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
