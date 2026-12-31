import json

import pytest
from cassette import Cassette, NotRecorded, request_key


def request(text="Hi", **more):
    return {"model": "small-1", "messages": [{"role": "user", "content": text}]} | more


@pytest.fixture
def path(tmp_path):
    return tmp_path / "tape.json"


class Model:
    def __init__(self):
        self.calls = 0

    def __call__(self, request):
        self.calls += 1
        if request["messages"][0]["content"] == "crash":
            raise TimeoutError
        return f"answer {self.calls}"


def recorded(path, *requests):
    cassette = Cassette(path, "record", Model())
    for r in requests:
        cassette.answer(r)
    cassette.save()


def test_the_key():
    assert request_key({"b": 1, "a": "ü"}) == request_key({"a": "ü", "b": 1}) == "4e7ff4080b1a00ac"
    assert request_key(request(metadata={"user": "ada"})) == request_key(request())
    assert request_key(request(temperature=0)) != request_key(request())
    assert request_key(request()) != request_key(request("hi"))


def test_known_and_unknown(path):
    model = Model()
    cassette = Cassette(path, "record", model)
    assert [cassette.answer(request(t)) for t in ("a", "b", "a")] == ["answer 1", "answer 2", "answer 1"]
    cassette.save()
    again = Cassette(path, "record", model)
    assert again.answer(request("b")) == "answer 2"
    assert model.calls == 2


def test_the_file_is_for_people(path):
    recorded(path, request("é", metadata={"user": "ada"}), request("b"))
    text = path.read_text("utf-8")
    data = json.loads(text)
    assert text == json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    assert list(data) == sorted([request_key(request("é")), request_key(request("b"))])
    assert data[request_key(request("é"))] == {"request": request("é"), "answer": "answer 1"}
    assert [p.name for p in path.parent.iterdir()] == ["tape.json"]


def test_nothing_new_is_not_written(path):
    recorded(path, request("a"))
    path.write_text(path.read_text() + "\n")
    before = path.read_bytes()
    cassette = Cassette(path, "record", Model())
    cassette.answer(request("a"))
    cassette.save()
    assert path.read_bytes() == before
    replay = Cassette(path.parent / "no.json", "replay")
    replay.save()
    assert not (path.parent / "no.json").exists()


def test_a_missing_answer_explains_itself(path):
    with pytest.raises(NotRecorded) as error:
        Cassette(path, "replay").answer({"messages": []})
    assert str(error.value) == f"no answer for {request_key({'messages': []})} (model ?)."
    recorded(path, request("a", temperature=0, top_p=1), request("b", temperature=1))
    with pytest.raises(NotRecorded) as error:
        Cassette(path, "replay").answer(request("c", temperature=1, metadata=1))
    nearest = request_key(request("b", temperature=1))
    assert str(error.value).endswith(f"(model small-1). Nearest: {nearest}, it differs in messages")
    with pytest.raises(NotRecorded, match="differs in messages, temperature$"):
        Cassette(path, "replay").answer(request("c"))


def test_asking_again_once(path):
    recorded(path, request("a"), request("b"))
    model = Model()
    model.calls = 10
    cassette = Cassette(path, "refresh", model)
    assert [cassette.answer(request(t)) for t in ("a", "a", "c")] == ["answer 11", "answer 11", "answer 12"]
    cassette.save()
    replay = Cassette(path, "replay")
    assert [replay.answer(request(t)) for t in "abc"] == ["answer 11", "answer 2", "answer 12"]


def test_a_failure_is_not_recorded(path):
    cassette = Cassette(path, "record", Model())
    with pytest.raises(TimeoutError):
        cassette.answer(request("crash"))
    assert cassette.unused() == []
    recorded(path, request("a"))
    refresh = Cassette(path, "refresh", lambda r: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        refresh.answer(request("a"))
    refresh.save()
    assert Cassette(path, "replay").answer(request("a")) == "answer 1"


def test_old_answers(path):
    recorded(path, request("a"), request("b"), request("c"))
    cassette = Cassette(path, "replay")
    cassette.answer(request("b"))
    old = sorted([request_key(request("a")), request_key(request("c"))])
    assert cassette.unused() == old
    cassette.save()
    assert len(json.loads(path.read_text())) == 3
    cassette.save(prune=True)
    assert list(json.loads(path.read_text())) == [request_key(request("b"))]


def test_messages_that_go_on(path):
    cassette = Cassette(path, "record", Model())
    messages = [{"role": "user", "content": "a"}]
    cassette.answer({"model": "m", "messages": messages})
    messages.append({"role": "assistant", "content": "x"})
    cassette.save()
    [entry] = json.loads(path.read_text()).values()
    assert len(entry["request"]["messages"]) == 1


def test_wrong_use(path):
    for arguments in (("record",), ("refresh",), ("play", Model())):
        with pytest.raises(ValueError):
            Cassette(path, *arguments)
