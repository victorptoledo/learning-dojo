# Rows to Documents

Practice for *Document Flattener*. Now go the other way. A product page needs the product, its shop and its reviews. In SQL these are three tables. In a document database you put together **what is read together**, and one read is enough. But a document must not grow forever: 50,000 reviews do not belong into it. Write `documents.py`.

**`build(products, shops, reviews, newest=3) -> list[dict]`** gets three lists of dictionaries and returns one document for each product, in the order of `products`:

```python
{
    "_id": "p1", "name": "Teapot", "cents": 1900,
    "shop": {"_id": "s1", "name": "Tea & Co"},
    "reviews": {"count": 212, "stars": 4.3, "newest": [{"by": "ada", "stars": 5, "text": "…"}]},
}
```

- **Extended reference**: from the shop, copy only `_id` and `name`: what the page shows and what hardly ever changes. A shop that does not exist is `None`.
- **Subset**: only the `newest` reviews, by `written` (an ISO text), the newest first; the same time: the higher `id` first. A review in the document has only `by`, `stars` and `text`.
- **Computed**: `count` is the number of **all** reviews. `stars` is their average with one digit (`round`), or `None` without any.
- Products have `id`, `name`, `cents` and `shop_id`. Shops have `id`, `name` and more. Reviews have `id`, `product_id`, `by`, `stars`, `text` and `written`.

**`add_review(document, review, newest=3) -> dict`** returns a new document after **one** more review, without reading the old ones. The review is newer than all others. For the average you need the sum, so keep it: `build` also writes `"sum"` into `reviews`. The old document stays as it is.

**`renamed(documents, shop) -> list[str]`**: the price of a copy. The shop has a new name: return the ids of the documents that must be written again (its name there is different), in their order.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
