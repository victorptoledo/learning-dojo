from datetime import timedelta

from token_bucket import TokenBucket


def test_two_tokens_then_a_refusal():
    bucket = TokenBucket(2, 1, timedelta(minutes=1))
    assert bucket.try_acquire()
    assert bucket.try_acquire()
    assert not bucket.try_acquire()
