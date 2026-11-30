"""Stage 3 contract: a TCP byte stream rebuilt from segments in any order, with sequence numbers that wrap."""

import random

from net import Reassembler


def test_in_order_segments_are_delivered_at_once():
    stream = Reassembler(1000)
    assert stream.receive(1000, b"hello ") == b"hello "
    assert stream.receive(1006, b"world") == b"world"
    assert stream.ack == 1011
    assert stream.buffered == 0


def test_a_gap_holds_later_bytes_until_it_is_filled():
    stream = Reassembler(0)
    assert stream.receive(5, b"world") == b""
    assert stream.buffered == 5
    assert stream.ack == 0
    assert stream.receive(0, b"hello") == b"helloworld"
    assert (stream.ack, stream.buffered) == (10, 0)


def test_duplicates_and_old_segments_deliver_nothing_twice():
    stream = Reassembler(100)
    stream.receive(100, b"abcdef")
    assert stream.receive(100, b"abcdef") == b""
    assert stream.receive(102, b"cd") == b""
    assert stream.ack == 106


def test_a_segment_that_overlaps_the_delivered_bytes_gives_only_its_new_part():
    stream = Reassembler(100)
    stream.receive(100, b"abcd")
    assert stream.receive(102, b"cdefg") == b"efg"
    assert stream.ack == 107


def test_overlapping_held_segments_keep_the_first_bytes_received():
    stream = Reassembler(0)
    stream.receive(4, b"EFGH")
    stream.receive(6, b"xyIJ")
    assert stream.buffered == 6
    assert stream.receive(0, b"ABCD") == b"ABCDEFGHIJ"


def test_sequence_numbers_wrap_at_two_to_the_thirty_two():
    start = 2**32 - 3
    stream = Reassembler(start)
    assert stream.receive(2, b"fgh") == b""  # bytes 5..7 of the stream, after the wrap
    assert stream.receive(start, b"abcde") == b"abcdefgh"
    assert stream.ack == 5
    assert stream.receive(start + 1, b"bc") == b"", "an old segment from before the wrap came back"


def test_bytes_beyond_the_window_are_not_kept():
    stream = Reassembler(0)
    stream.receive(65530, b"0123456789")
    assert stream.buffered == 5
    stream.receive(70000, b"far")
    assert stream.buffered == 5


def test_a_shuffled_stream_with_duplicates_is_rebuilt_exactly():
    rng = random.Random(7)
    data = bytes(rng.randrange(256) for _ in range(20_000))
    start = 2**32 - 10_000
    segments = []
    position = 0
    while position < len(data):
        size = rng.randint(1, 1400)
        segments.append(((start + position) % 2**32, data[position : position + size]))
        position += size
    segments += rng.sample(segments, 10)
    rng.shuffle(segments)

    stream = Reassembler(start)
    received = b"".join(stream.receive(seq, chunk) for seq, chunk in segments)
    assert received == data
    assert stream.ack == (start + len(data)) % 2**32
    assert stream.buffered == 0
