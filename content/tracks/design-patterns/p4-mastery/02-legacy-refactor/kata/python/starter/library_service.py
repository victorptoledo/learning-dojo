"""The library's whole back office in one class, grown over eight years. It works, and the
characterisation tests prove it. Your job is to make it changeable without changing what it
does. See README.md for the rules."""

from datetime import date, timedelta


class LibraryService:
    def __init__(self) -> None:
        # isbn -> [title, "in" or "out"]
        self._books: dict[str, list[str]] = {}
        # member id -> "student", "staff" or "guest"
        self._members: dict[str, str] = {}
        # isbn -> (member id, due date)
        self._loans: dict[str, tuple[str, date]] = {}
        # member id -> unpaid fines in cents
        self._fines: dict[str, int] = {}
        self._outbox: list[str] = []

    def add_book(self, isbn: str, title: str | None) -> None:
        if not isbn or not isbn.strip():
            raise ValueError("isbn is required")
        if not title or not title.strip():
            raise ValueError("title is required")
        if isbn in self._books:
            raise ValueError(f"book exists: {isbn}")
        self._books[isbn] = [title, "in"]

    def add_member(self, member_id: str, member_type: str) -> None:
        if not member_id or not member_id.strip():
            raise ValueError("member id is required")
        if member_type != "student" and member_type != "staff" and member_type != "guest":
            raise ValueError(f"unknown member type: {member_type}")
        if member_id in self._members:
            raise ValueError(f"member exists: {member_id}")
        self._members[member_id] = member_type
        self._fines[member_id] = 0

    def borrow(self, member_id: str, isbn: str, today: date) -> date:
        member_type = self._members.get(member_id)
        if member_type is None:
            raise ValueError(f"unknown member: {member_id}")
        book = self._books.get(isbn)
        if book is None:
            raise ValueError(f"unknown book: {isbn}")
        if book[1] == "out":
            raise RuntimeError(f"already on loan: {isbn}")
        if self._fines[member_id] > 500:
            raise RuntimeError(f"unpaid fines: {member_id}")
        count = 0
        for loan in self._loans.values():
            if loan[0] == member_id:
                count += 1
        if member_type == "student":
            limit = 3
        elif member_type == "staff":
            limit = 10
        else:
            limit = 1
        if count >= limit:
            raise RuntimeError(f"loan limit reached: {member_id}")
        if member_type == "student":
            due = today + timedelta(days=14)
        elif member_type == "staff":
            due = today + timedelta(days=28)
        else:
            due = today + timedelta(days=7)
        book[1] = "out"
        self._loans[isbn] = (member_id, due)
        self._outbox.append(f'{member_id}: you borrowed "{book[0]}", due {due}')
        return due

    def give_back(self, member_id: str, isbn: str, today: date) -> int:
        loan = self._loans.get(isbn)
        if loan is None or loan[0] != member_id:
            raise RuntimeError(f"{member_id} has not borrowed {isbn}")
        days_late = max(0, (today - loan[1]).days)
        member_type = self._members[member_id]
        if member_type == "student":
            fee = min(500, days_late * 10)
        elif member_type == "staff":
            fee = 0
        else:
            fee = days_late * 50
        del self._loans[isbn]
        self._books[isbn][1] = "in"
        self._fines[member_id] += fee
        if fee > 0:
            title = self._books[isbn][0]
            self._outbox.append(f'{member_id}: "{title}" was {days_late} days late, fee {fee // 100}.{fee % 100:02d}')
        return fee

    def pay_fine(self, member_id: str, cents: int) -> None:
        if member_id not in self._members:
            raise ValueError(f"unknown member: {member_id}")
        if cents <= 0:
            raise ValueError("payment must be positive")
        owed = self._fines[member_id]
        if cents > owed:
            raise ValueError(f"payment exceeds fines: {owed}")
        self._fines[member_id] = owed - cents

    def fines(self, member_id: str) -> int:
        if member_id not in self._members:
            raise ValueError(f"unknown member: {member_id}")
        return self._fines[member_id]

    def overdue_report(self, today: date) -> str:
        lines = {}
        for isbn, loan in self._loans.items():
            if loan[1] < today:
                days = (today - loan[1]).days
                title = self._books[isbn][0]
                lines[(loan[0], isbn)] = f"{loan[0]} {title} ({days} days)"
        if not lines:
            return "Nothing overdue"
        out = f"Overdue on {today}:"
        for key in sorted(lines):
            out += "\n- " + lines[key]
        return out

    def outbox(self) -> list[str]:
        return list(self._outbox)
