from trust import Decision, Session, Tool

TOOLS = [Tool("web", reads_outside=True), Tool("mail", acts=True)]


def test_a_mail_before_and_after():
    session = Session(TOOLS)
    assert session.decide("mail", {"to": "ada"}) == Decision(True, "clean")
    session.done("web", "shop.example")
    assert session.decide("mail", {"to": "ada"}) == Decision(False, "ask a person: read shop.example before")
