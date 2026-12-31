import copy

from documents import add_review, build, renamed

PRODUCTS = [{"id": p, "name": p.upper(), "cents": 100, "shop_id": s} for p, s in [("b", "s1"), ("a", "s2"), ("c", "s1"), ("d", "gone")]]
SHOPS = [{"id": "s1", "name": "One", "city": "Rome"}, {"id": "s2", "name": "Two", "city": "Oslo"}]


def review(id, product, stars, written):
    return {"id": id, "product_id": product, "by": f"u{id}", "stars": stars, "text": f"t{id}", "written": written}


REVIEWS = [
    review(1, "b", 5, "2031-01-01T10:00"),
    review(4, "b", 2, "2031-01-02T10:00"),
    review(3, "b", 4, "2031-01-02T10:00"),
    review(2, "b", 4, "2031-01-03T10:00"),
    review(5, "a", 1, "2030-01-01T10:00"),
    review(6, "x", 1, "2030-01-01T10:00"),
]


def writers(document):
    return [r["by"] for r in document["reviews"]["newest"]]


def test_each_product_in_order():
    documents = build(PRODUCTS, SHOPS, REVIEWS)
    assert [d["_id"] for d in documents] == ["b", "a", "c", "d"]
    assert [d["shop"] for d in documents] == [{"_id": "s1", "name": "One"}, {"_id": "s2", "name": "Two"}, {"_id": "s1", "name": "One"}, None]


def test_the_newest_and_the_numbers_of_all():
    b, a, c, _ = build(PRODUCTS, SHOPS, REVIEWS)
    assert writers(b) == ["u2", "u4", "u3"]
    assert (b["reviews"]["count"], b["reviews"]["sum"], b["reviews"]["stars"]) == (4, 15, 3.8)
    assert set(b["reviews"]["newest"][0]) == {"by", "stars", "text"}
    assert writers(a) == ["u5"]
    assert c["reviews"] == {"count": 0, "sum": 0, "stars": None, "newest": []}
    assert writers(build(PRODUCTS, SHOPS, REVIEWS, newest=1)[0]) == ["u2"]


def test_the_rows_stay_as_they_are():
    before = copy.deepcopy((PRODUCTS, SHOPS, REVIEWS))
    build(PRODUCTS, SHOPS, REVIEWS)
    assert (PRODUCTS, SHOPS, REVIEWS) == before


def test_one_more_review_is_the_same_as_building_again():
    more = [review(7, "b", 1, "2032-01-01"), review(8, "b", 5, "2032-01-02")]
    document = build(PRODUCTS, SHOPS, REVIEWS, newest=2)[0]
    before = copy.deepcopy(document)
    changed = add_review(add_review(document, more[0], newest=2), more[1], newest=2)
    assert changed == build(PRODUCTS, SHOPS, REVIEWS + more, newest=2)[0]
    assert document == before


def test_the_first_review():
    c = build(PRODUCTS, SHOPS, REVIEWS)[2]
    assert add_review(c, review(9, "c", 4, "2032"))["reviews"] == {"count": 1, "sum": 4, "stars": 4.0, "newest": [{"by": "u9", "stars": 4, "text": "t9"}]}


def test_the_price_of_a_copy():
    documents = build(PRODUCTS, SHOPS, REVIEWS)
    assert renamed(documents, {"id": "s1", "name": "Uno"}) == ["b", "c"]
    assert renamed(documents, {"id": "s1", "name": "One", "city": "Paris"}) == []
    assert renamed(documents, {"id": "s9", "name": "Nine"}) == []
