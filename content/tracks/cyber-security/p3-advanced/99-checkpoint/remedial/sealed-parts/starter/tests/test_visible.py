import hashlib

from parts import read_lock, verify


def test_a_package_that_was_changed():
    lock = read_lock("left-pad==1.3.0 sha256:" + hashlib.sha256(b"good").hexdigest())
    assert verify(lock, {"left-pad": ("1.3.0", b"good")}) == []
    assert verify(lock, {"left-pad": ("1.3.0", b"evil")}) == ["left-pad: the content was changed"]
