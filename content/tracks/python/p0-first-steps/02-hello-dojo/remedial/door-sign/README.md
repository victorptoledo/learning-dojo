# Door Sign

Practice for *Hello, Dojo*. Write two functions in `sign.py`.

`door_sign(room, *, busy=False) -> str` returns the text of the sign on a door:

```python
door_sign("Library")               # "Library: come in"
door_sign("  Lab 2 ")              # "Lab 2: come in"      (spaces around are removed)
door_sign("Library", busy=True)    # "Library: do not disturb"
door_sign("   ")                   # "Room: come in"       (a blank room is called "Room")
```

`busy` is **keyword-only**: `door_sign("Library", True)` must raise `TypeError`.

`main(argv: list[str]) -> int` prints **one sign per word** in `argv` and returns `0`. The word
`--busy`, anywhere in `argv`, makes every sign busy and is not a room. With no rooms at all it
prints nothing and returns `1`.

```text
$ python sign.py Library Lab --busy
Library: do not disturb
Lab: do not disturb
```

Run the visible tests with `uv run pytest`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
