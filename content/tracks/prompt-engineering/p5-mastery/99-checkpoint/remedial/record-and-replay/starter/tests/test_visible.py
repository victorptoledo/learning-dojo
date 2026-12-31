from cassette import Cassette


def test_one_call_is_enough(tmp_path):
    calls = []
    request = {"model": "small-1", "messages": [{"role": "user", "content": "Hi"}]}
    first = Cassette(tmp_path / "hi.json", "record", lambda r: calls.append(r) or "Hello!")
    assert first.answer(request) == "Hello!"
    first.save()
    assert Cassette(tmp_path / "hi.json", "replay").answer(request) == "Hello!"
    assert len(calls) == 1
