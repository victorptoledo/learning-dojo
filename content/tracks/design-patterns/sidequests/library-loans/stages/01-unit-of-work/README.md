Write `UnitOfWork(Database db)`: the books touched by one business operation, written together.

| Method | Does |
| --- | --- |
| `find(isbn)` | the book, loading it from the database the first time only (**identity map**: the same object every time in this unit), or `null` if there is none or it was removed in this unit |
| `add(book)` | registers a new book; one already tracked (same ISBN) is an `IllegalStateException` |
| `remove(book)` | registers a deletion; a book this unit does not track (another object, even with the same ISBN) is an `IllegalStateException`; removing a book added in this unit just forgets it |
| `commit()` | one `db.transaction`: inserts (in the order added), then updates, then deletes; then the unit starts empty |
| `rollback()` | forgets everything tracked; nothing is written |

**Updates** are for loaded books whose row (`isbn`, `title`, `available`) now differs from the
row loaded: keep a snapshot when loading and compare at commit, so a change undone is no change.
If the transaction throws, the exception goes to the caller and nothing is written (the fake
database guarantees it).

> [!NOTE]
> This is what an ORM session does behind `save()`: one round trip per change, all or nothing,
> and never two objects for one row.
