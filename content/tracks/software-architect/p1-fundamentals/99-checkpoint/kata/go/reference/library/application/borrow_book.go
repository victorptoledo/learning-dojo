package application

import (
	"fmt"
	"time"

	"dojo/library/domain"
)

// BorrowBook is the use case: a member borrows a book.
type BorrowBook struct {
	books    domain.Books
	loans    domain.Loans
	notifier domain.Notifier
	now      func() time.Time
	policy   domain.LoanPolicy
}

func NewBorrowBook(books domain.Books, loans domain.Loans, notifier domain.Notifier, now func() time.Time) *BorrowBook {
	return &BorrowBook{books: books, loans: loans, notifier: notifier, now: now}
}

func (b *BorrowBook) Borrow(memberID, isbn string) (domain.Loan, error) {
	if _, ok := b.books.Find(isbn); !ok {
		return domain.Loan{}, fmt.Errorf("unknown book %s", isbn)
	}
	if _, lent := b.loans.ByISBN(isbn); lent {
		return domain.Loan{}, domain.LoanRefusedError{Reason: "already on loan: " + isbn}
	}
	today := domain.Day(b.now())
	if err := b.policy.CheckCanBorrow(b.loans.ByMember(memberID), today); err != nil {
		return domain.Loan{}, err
	}
	loan := domain.Loan{ISBN: isbn, MemberID: memberID, BorrowedOn: today, DueOn: b.policy.DueDate(today)}
	b.loans.Add(loan)
	b.notifier.Send(memberID, "Due back on "+loan.DueOn.Format(time.DateOnly))
	return loan, nil
}
