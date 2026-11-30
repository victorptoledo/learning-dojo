"""Characterisation tests: they pin today's behaviour of Dispatcher, so they pass before and
after the refactoring. Keep them green after every small step."""

import pytest
from dispatcher import Dispatcher


def test_email_goes_out_at_any_hour_for_free():
    dispatcher = Dispatcher()
    assert dispatcher.send("email", "ana", "Your invoice is ready", 23)
    assert dispatcher.sent() == ["EMAIL ana: Your invoice is ready"]
    assert dispatcher.cost_cents() == 0


def test_sms_and_push_wait_for_the_morning():
    dispatcher = Dispatcher()
    assert not dispatcher.send("sms", "bo", "Code 1234", 23)
    assert not dispatcher.send("push", "bo", "New message", 6)
    assert dispatcher.held() == ["SMS bo: Code 1234", "PUSH bo: New message"]
    assert dispatcher.release_held(5) == 0
    assert dispatcher.release_held(9) == 2
    assert dispatcher.sent() == ["SMS bo: Code 1234", "PUSH bo: New message"]
    assert dispatcher.cost_cents() == 6


def test_unknown_channels_are_refused():
    with pytest.raises(ValueError, match="^unknown channel: fax$"):
        Dispatcher().send("fax", "cy", "hi", 10)
