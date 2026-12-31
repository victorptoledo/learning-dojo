from datadiff import diff, report


def test_one_cent():
    before = [{"id": 1, "cents": 500}, {"id": 2, "cents": 700}]
    after = [{"id": 2, "cents": 699}, {"id": 1, "cents": 500}, {"id": 3, "cents": 1}]
    result = diff(before, after, key=["id"])
    assert result.changed == {"cents": [(2,)]}
    assert report(result) == "1 row added, 0 rows removed, 1 row changed, 1 row the same\ncents: 1 row, for example 2"
