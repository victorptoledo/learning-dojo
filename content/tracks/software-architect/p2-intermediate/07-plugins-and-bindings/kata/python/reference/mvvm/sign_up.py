import re
from typing import Protocol

from mvvm.observable import Observable


class AccountTakenError(Exception):
    """The email already has an account."""


class AccountService(Protocol):
    """The model side: creates accounts."""

    def create(self, email: str, password: str) -> None:
        """Raises AccountTakenError when the email is in use."""
        ...


class SignUpViewModel:
    """The view model of a sign-up form: no UI types, only observables and commands."""

    def __init__(self, accounts: AccountService) -> None:
        self._accounts = accounts
        self.email = Observable("")
        self.password = Observable("")
        self.email_error: Observable[str | None] = Observable(None)
        self.password_error: Observable[str | None] = Observable(None)
        self.can_submit = Observable(False)
        self.status = Observable("")
        self._busy = False
        self.email.subscribe(self._update)
        self.password.subscribe(self._update)

    def submit(self) -> bool:
        if not self.can_submit.value:
            return False
        self._busy = True
        self._update()
        self.status.value = "Creating account..."
        try:
            self._accounts.create(self.email.value.strip(), self.password.value)
        except AccountTakenError:
            self.status.value = "Email already registered"
            return False
        else:
            self.status.value = "Account created"
            self.password.value = ""
            return True
        finally:
            self._busy = False
            self._update()

    def _update(self, _changed: str = "") -> None:
        email, password = self.email.value.strip(), self.password.value
        valid = re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) is not None
        long_enough = len(password) >= 8
        self.email_error.value = None if valid or not email else "Enter a valid email"
        self.password_error.value = None if long_enough or not password else "At least 8 characters"
        self.can_submit.value = valid and long_enough and not self._busy
