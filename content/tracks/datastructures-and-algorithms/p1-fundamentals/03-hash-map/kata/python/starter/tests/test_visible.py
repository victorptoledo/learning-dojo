from chained_hash_map import ChainedHashMap


def test_put_get_and_replace():
    ages = ChainedHashMap[str, int]()
    assert ages.put("ada", 36) is None
    assert ages.put("ada", 37) == 36
    assert ages.get("ada") == 37
    assert len(ages) == 1


def test_a_new_map_has_sixteen_buckets():
    assert ChainedHashMap[str, str]().bucket_count() == 16
