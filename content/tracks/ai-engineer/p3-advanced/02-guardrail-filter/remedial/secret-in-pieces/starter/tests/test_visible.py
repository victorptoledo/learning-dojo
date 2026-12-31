from stream_filter import StreamFilter


def test_three_harmless_parts():
    stream = StreamFilter(["sk-live-42abc"])
    assert stream.feed("The key is sk-li") == "The key is "
    assert stream.feed("ve-4") == ""
    assert stream.feed("2abc, bye") == "[hidden], bye"
    assert stream.close() == ""
    assert stream.found == 1
