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
        # TODO: recompute email_error, password_error and can_submit when an input changes

    def submit(self) -> bool:
        raise NotImplementedError("todo create the account")
