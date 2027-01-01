from bloom_filter import BloomFilter


def test_an_added_item_is_always_found():
    bloom = BloomFilter(1024, 3)
    bloom.add("user:42")
    assert bloom.might_contain("user:42")


def test_an_empty_filter_contains_nothing():
    assert not BloomFilter(1024, 3).might_contain("user:42")
