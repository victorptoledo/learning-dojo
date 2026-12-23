from telemetry import redact, route_of


def test_a_placeholder_matches_one_segment():
    assert route_of("/orders/8812", ["/pay", "/orders/{id}"]) == "/orders/{id}"


def test_a_password_is_hidden():
    assert redact({"user": "ana", "password": "x"}) == {"user": "ana", "password": "[redacted]"}
