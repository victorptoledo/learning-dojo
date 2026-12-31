from receiver import Ack, Receiver


def test_the_third_piece_comes_too_early():
    receiver = Receiver(100)
    assert receiver.segment(0, b"one ") == Ack(4, 96)
    assert receiver.segment(8, b"three") == Ack(4, 96, ((8, 13),))
    assert receiver.segment(4, b"two ") == Ack(13, 87)
    assert receiver.read(100) == b"one two three"
