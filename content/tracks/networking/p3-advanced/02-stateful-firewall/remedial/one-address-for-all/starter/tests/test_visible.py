from nat import Nat, Packet


def test_a_question_and_its_answer():
    nat = Nat("203.0.113.5", range(40000, 40010))
    assert nat.out(Packet("10.0.0.2", 5000, "8.8.8.8", 53), now=0) == Packet("203.0.113.5", 40000, "8.8.8.8", 53)
    assert nat.back(Packet("8.8.8.8", 53, "203.0.113.5", 40000), now=1) == Packet("8.8.8.8", 53, "10.0.0.2", 5000)
    assert nat.back(Packet("6.6.6.6", 53, "203.0.113.5", 40000), now=1) is None
