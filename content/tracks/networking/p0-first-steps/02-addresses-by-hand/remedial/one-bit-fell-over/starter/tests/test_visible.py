from header import Header, checksum, forward, read

PACKET = bytes.fromhex("4500 001c 0000 4000 4011 b97a c0a8 0001 c0a8 0005 dead beef cafe f00d")


def test_a_packet_on_its_way():
    assert checksum(bytes([0x00, 0x01, 0xF2, 0x03])) == 0x0DFB
    assert read(PACKET) == Header(20, 28, 64, 17, "192.168.0.1", "192.168.0.5")
    after = forward(PACKET)
    assert after is not None
    assert read(after).ttl == 63
