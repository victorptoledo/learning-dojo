from collections.abc import Callable

import pytest
from mvvm.observable import Observable
from mvvm.sign_up import AccountTakenError, SignUpViewModel


def test_an_observable_emits_now_then_only_on_change_until_unsubscribed():
    name: Observable[str | None] = Observable("a")
    seen = []
    stop = name.subscribe(seen.append)
    for value in ("b", "b", None, None):
        name.value = value
    stop()
    name.value = "c"
    assert seen == ["a", "b", None]
    assert name.value == "c"


def test_a_listener_may_unsubscribe_while_being_notified():
    number, seen, other = Observable(0), [], []

    def once(value: int) -> None:
        seen.append(value)
        if value == 1:
            stop()

    stop = number.subscribe(once)
    number.subscribe(other.append)
    number.value = 1
    number.value = 2
    assert seen == [0, 1]
    assert other == [0, 1, 2]


class FakeAccounts:
    def __init__(self, on_create: Callable[[], None] = lambda: None) -> None:
        self.created: list[tuple[str, str]] = []
        self.on_create = on_create

    def create(self, email: str, password: str) -> None:
        self.on_create()
        self.created.append((email, password))


@pytest.mark.parametrize(
    "bad", ["ana", "ana@", "@x.com", "ana@x", "a@b@c.com", "ana@x.", "a na@x.com", "ana@.com"]
)
def test_an_invalid_email_is_an_error(bad):
    form = SignUpViewModel(FakeAccounts())
    assert form.email_error.value is None
    form.email.value = bad
    assert form.email_error.value == "Enter a valid email"
    for fine in ("ana@example.com", ""):
        form.email.value = fine
        assert form.email_error.value is None


def test_a_short_password_is_an_error():
    form = SignUpViewModel(FakeAccounts())
    for password, error in (("short", "At least 8 characters"), ("long enough", None), ("", None)):
        form.password.value = password
        assert form.password_error.value == error


def test_can_submit_follows_the_inputs_and_a_bound_view_sees_every_change():
    accounts, button = FakeAccounts(), []
    form = SignUpViewModel(accounts)
    form.can_submit.subscribe(button.append)
    form.email.value = "ana@example.com"
    form.password.value = "secret-pass"
    form.password.value = "secret-pass2"
    form.email.value = "nope"
    assert button == [False, True, False]
    assert form.submit() is False
    assert accounts.created == []


def test_submit_disables_the_button_while_working_and_reports_success():
    during, statuses = [], []
    accounts = FakeAccounts(lambda: during.append(form.can_submit.value))
    form = SignUpViewModel(accounts)
    form.status.subscribe(statuses.append)
    form.email.value = "  ana@example.com "
    form.password.value = "secret-pass"
    assert form.submit() is True
    assert during == [False]
    assert accounts.created == [("ana@example.com", "secret-pass")]
    assert statuses == ["", "Creating account...", "Account created"]
    assert form.password.value == ""
    assert form.can_submit.value is False


def test_a_taken_email_is_reported_and_the_form_can_be_submitted_again():
    def taken() -> None:
        raise AccountTakenError

    form = SignUpViewModel(FakeAccounts(taken))
    form.email.value = "ana@example.com"
    form.password.value = "secret-pass"
    assert form.submit() is False
    assert form.status.value == "Email already registered"
    assert form.password.value == "secret-pass"
    assert form.can_submit.value is True
