from library.domain.loan import Loan


class InMemoryLoans:
    """Driven adapter: the open loans, in memory."""

    def __init__(self) -> None:
        self._loans: list[Loan] = []

    def by_member(self, member_id: str) -> list[Loan]:
        return [loan for loan in self._loans if loan.member_id == member_id]

    def by_isbn(self, isbn: str) -> Loan | None:
        return next((loan for loan in self._loans if loan.isbn == isbn), None)

    def add(self, loan: Loan) -> None:
        self._loans.append(loan)

    def remove(self, isbn: str) -> None:
        self._loans = [loan for loan in self._loans if loan.isbn != isbn]


INSTANCE = InMemoryLoans()
