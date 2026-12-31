# Lost and Found

Practice for *Checkpoint 2*. A station keeps the things that people lose. `Item(int id, String name,
String place, String owner)` is written; `owner` is `null` until somebody claims it.

## 1. `Catalog<K extends Comparable<K>, V>`

A catalog finds the key of a value by itself, with the function that its constructor receives:
`new Catalog<Integer, Item>(Item::id)`.

| Method | Does |
| --- | --- |
| `add(value)` | Stores it. `IllegalStateException` with the message `duplicate key 7` when the key is taken |
| `replace(value)` | Puts it in the place of the value with the same key. `NoSuchElementException` with the message `no 7` when there is none |
| `find(key)` | An `Optional` |
| `where(filter)` | The values that match, **in key order**, as an unmodifiable list |

The constructor takes a `Function<? super V, ? extends K>` and `where` takes a `Predicate<? super V>`, so
a function on a supertype works as well.

## 2. `LostAndFound`

| Method | Does |
| --- | --- |
| `report(name, place)` | Stores a new item with the next id (1, 2, 3...) and returns it |
| `claim(id, owner)` | Sets the owner and returns the new item. Throws the exceptions below |
| `waitingByPlace()` | Place → the names of the items without an owner, places sorted, names sorted |

`claim` throws `ClaimException.Unknown` for an id that does not exist and
`ClaimException.AlreadyClaimed` when the item has an owner. Both are written: they extend the sealed
`ClaimException`, so a caller can `switch` over them.

> Tip: a `TreeMap` keeps the keys in order, `putIfAbsent` returns the old value, and
> `find(id).orElseThrow(() -> new ClaimException.Unknown(id))`. For the last method:
> `Collectors.groupingBy(Item::place, TreeMap::new, Collectors.mapping(...))` on a sorted stream.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
