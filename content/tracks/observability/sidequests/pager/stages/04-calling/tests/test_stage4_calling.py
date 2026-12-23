from pager import DeadMan, Escalation

STEPS = [{"to": "ana", "wait": 300}, {"to": "bo", "wait": 600}]


class Phone:
    """Records calls, and fails for the people in `broken`."""

    def __init__(self, *broken, error=None):
        self.calls = []
        self.broken = set(broken)
        self.error = error

    def __call__(self, to, text):
        self.calls.append((to, text))
        if to in self.broken:
            if self.error:
                raise self.error
            return False
        return None


def run(escalation, until, step=5):
    for now in range(0, until + 1, step):
        escalation.tick(now)


def test_stage4_calls_the_first_at_once_and_escalates():
    phone = Phone()
    calls = Escalation(STEPS, phone, rounds=1)
    assert calls.open("db", "it is down", 0) is True
    assert phone.calls == [("ana", "it is down")]
    run(calls, 1200)
    assert calls.log("db") == [(0, "sent to ana"), (300, "sent to bo"), (900, "nobody answered")]
    assert calls.state("db") == "unanswered"


def test_stage4_starts_again_from_the_first():
    calls = Escalation(STEPS, Phone(), rounds=2)
    calls.open("db", "down", 0)
    run(calls, 3000)
    assert [now for now, _ in calls.log("db")] == [0, 300, 900, 1200, 1800]


def test_stage4_ack_stops_the_calls():
    phone = Phone()
    calls = Escalation(STEPS, phone)
    calls.open("db", "down", 0)
    assert calls.ack("db", "ana", 100) is True
    run(calls, 2000)
    assert len(phone.calls) == 1
    assert calls.log("db")[-1] == (100, "acknowledged by ana")
    assert calls.ack("db", "bo", 200) is False
    assert calls.ack("other", "bo", 200) is False
    assert calls.state("db") == "acknowledged"


def test_stage4_an_unanswered_incident_can_still_be_taken():
    calls = Escalation(STEPS[:1], Phone(), rounds=1)
    calls.open("db", "down", 0)
    run(calls, 400)
    assert calls.state("db") == "unanswered"
    assert calls.ack("db", "ana", 500)


def test_stage4_retries_with_growing_pauses_then_calls_the_next():
    for phone in (Phone("ana"), Phone("ana", error=OSError("no network"))):
        calls = Escalation(STEPS, phone, rounds=1)
        calls.open("db", "down", 0)
        run(calls, 100)
        assert calls.log("db") == [
            (0, "failed to reach ana"),
            (10, "failed to reach ana"),
            (30, "failed to reach ana"),
            (70, "failed to reach ana"),
            (70, "sent to bo"),
        ]


def test_stage4_a_retry_that_works_waits_for_the_answer():
    phone = Phone("ana")
    calls = Escalation(STEPS, phone)
    calls.open("db", "down", 0)
    phone.broken.clear()
    run(calls, 310)
    assert calls.log("db") == [(0, "failed to reach ana"), (10, "sent to ana"), (310, "sent to bo")]


def test_stage4_nobody_can_be_reached():
    calls = Escalation(STEPS, Phone("ana", "bo"), retries=0, rounds=2)
    calls.open("db", "down", 0)
    assert calls.state("db") == "unanswered"
    assert len(calls.log("db")) == 5


def test_stage4_open_twice_and_again_after_the_end():
    phone = Phone()
    calls = Escalation(STEPS, phone)
    calls.open("db", "down", 0)
    assert calls.open("db", "down", 10) is False
    assert len(phone.calls) == 1
    assert calls.resolve("db", 20) is True
    assert calls.resolve("db", 21) is False
    assert calls.resolve("other", 21) is False
    run(calls, 1000)
    assert len(phone.calls) == 1
    assert calls.open("db", "down again", 1000) is True
    assert calls.log("db") == [(1000, "sent to ana")]
    assert calls.state("nothing") is None


def test_stage4_incidents_are_independent():
    def send(to, text):
        if text == "broken":
            raise RuntimeError("provider")

    calls = Escalation(STEPS, send)
    calls.open("one", "broken", 0)
    calls.open("two", "fine", 0)
    calls.tick(300)
    assert calls.log("two") == [(0, "sent to ana"), (300, "sent to bo")]


def test_stage4_dead_man():
    watch = DeadMan(["prometheus-a", "prometheus-b"], limit=120, now=0)
    watch.beat("prometheus-a", 60)
    assert watch.check(120) == []
    assert watch.check(121) == [("lost", "prometheus-b")]
    assert watch.check(150) == []
    watch.beat("prometheus-b", 200)
    watch.beat("new", 200)
    assert watch.check(200) == [("lost", "prometheus-a"), ("back", "prometheus-b")]
    assert watch.check(330) == [("lost", "new"), ("lost", "prometheus-b")]
