import random

from receiver import Ack, Receiver


def test_blocks_the_new_one_first():
    receiver = Receiver(100)
    assert receiver.segment(10, b"aa") == Ack(0, 100, ((10, 12),))
    assert receiver.segment(30, b"cc") == Ack(0, 100, ((30, 32), (10, 12)))
    assert receiver.segment(20, b"bb") == Ack(0, 100, ((20, 22), (10, 12), (30, 32)))
    assert receiver.segment(40, b"dd") == Ack(0, 100, ((40, 42), (10, 12), (20, 22)))
    assert receiver.segment(32, b"c") == Ack(0, 100, ((30, 33), (10, 12), (20, 22)))
    assert receiver.segment(0, b"") == Ack(0, 100, ((10, 12), (20, 22), (30, 33)))


def test_pieces_that_touch_become_one():
    receiver = Receiver(100)
    receiver.segment(10, b"aa")
    receiver.segment(14, b"cc")
    assert receiver.segment(12, b"bb").blocks == ((10, 16),)
    assert receiver.segment(5, b"x" * 20).blocks == ((5, 25),)


def test_the_first_bytes_stay():
    receiver = Receiver(100)
    receiver.segment(4, b"EF")
    receiver.segment(2, b"cdefgh")
    assert receiver.segment(0, b"ABCD") == Ack(8, 92)
    receiver.segment(6, b"XXij")
    assert receiver.read(50) == b"ABcdEFghij"


def test_everything_twice():
    receiver = Receiver(100)
    receiver.segment(0, b"abc")
    assert receiver.segment(0, b"abc") == Ack(3, 97)
    assert receiver.segment(1, b"bcd") == Ack(4, 96)
    receiver.segment(6, b"gh")
    assert receiver.segment(6, b"gh") == Ack(4, 96, ((6, 8),))


def test_no_place():
    receiver = Receiver(5)
    assert receiver.segment(0, b"abc") == Ack(3, 2)
    assert receiver.segment(3, b"defgh") == Ack(5, 0)
    assert receiver.segment(5, b"fgh") == Ack(5, 0)
    assert receiver.ready == 5
    assert receiver.read(2) == b"ab"
    assert receiver.segment(5, b"") == Ack(5, 2)
    assert receiver.segment(6, b"ghi") == Ack(5, 2, ((6, 7),))
    assert receiver.segment(5, b"f") == Ack(7, 0)
    assert receiver.read(9) == b"cdefg"
    assert receiver.read(9) == b""
    assert receiver.ready == 0


def test_waiting_pieces_do_not_make_the_window_smaller():
    receiver = Receiver(10)
    assert receiver.segment(5, b"fghij") == Ack(0, 10, ((5, 10),))
    assert receiver.segment(10, b"k") == Ack(0, 10, ((5, 10),))
    assert receiver.segment(0, b"abcde") == Ack(10, 0)


def test_a_terrible_network():
    rng = random.Random(7)
    text = bytes(rng.randrange(256) for _ in range(3000))
    receiver, got = Receiver(200), b""
    ack = Ack(0, 200)
    while len(got) < len(text):
        seq = max(0, ack.ack + rng.randint(-30, 150))
        ack = receiver.segment(seq, text[seq : seq + rng.randint(0, 60)])
        for first, end in ack.blocks:
            assert ack.ack < first < end <= ack.ack + ack.window
        got += receiver.read(rng.randint(0, 80))
    assert got == text
