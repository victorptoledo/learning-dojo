from zone import Answer, Record, Zone


def test_no_name_and_no_record():
    www = Record("www.example.com", "A", "192.0.2.1")
    zone = Zone("example.com", [Record("example.com", "NS", "ns1.example.com"), www])
    assert zone.answer("WWW.example.com", "a") == Answer("NOERROR", (www,))
    assert zone.answer("www.example.com", "AAAA") == Answer("NOERROR")
    assert zone.answer("nope.example.com", "A") == Answer("NXDOMAIN")
