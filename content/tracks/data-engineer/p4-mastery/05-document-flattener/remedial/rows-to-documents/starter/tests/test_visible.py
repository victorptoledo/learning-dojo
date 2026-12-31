from documents import build


def test_a_teapot():
    products = [{"id": "p1", "name": "Teapot", "cents": 1900, "shop_id": "s1"}]
    shops = [{"id": "s1", "name": "Tea & Co", "iban": "secret"}]
    reviews = [{"id": 1, "product_id": "p1", "by": "ada", "stars": 5, "text": "Nice", "written": "2031-05-01"}]
    assert build(products, shops, reviews) == [
        {
            "_id": "p1",
            "name": "Teapot",
            "cents": 1900,
            "shop": {"_id": "s1", "name": "Tea & Co"},
            "reviews": {"count": 1, "sum": 5, "stars": 5.0, "newest": [{"by": "ada", "stars": 5, "text": "Nice"}]},
        }
    ]
