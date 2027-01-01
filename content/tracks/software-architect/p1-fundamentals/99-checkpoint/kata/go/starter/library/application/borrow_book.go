package application

import (
	"fmt"
	"time"

	"dojo/library/adapters"
	"dojo/library/domain"
)

// BorrowBook is the use case: a member borrows a book.
type BorrowBook struct {
	books  *adapters.InMemoryBooks
	policy domain.LoanPolicy
}

func NewBorrowBook(books *adapters.InMemoryBooks) *BorrowBook {
	return &BorrowBook{books: books}
}

func (b *BorrowBook) Borrow(memberID, isbn string) (domain.Loan, error) {
	if _, ok := b.books.Find(isbn); !ok {
		return domain.Loan{}, fmt.Errorf("unknown book %s", isbn)
	}
	if _, lent := adapters.DefaultLoans.ByISBN(isbn); lent {
		return domain.Loan{}, domain.LoanRefusedError{Reason: "already on loan: " + isbn}
	}
	if err := b.policy.CheckCanBorrow(adapters.DefaultLoans.ByMember(memberID)); err != nil {
		return domain.Loan{}, err
	}
	loan := domain.Loan{ISBN: isbn, MemberID: memberID, BorrowedOn: domain.Day(time.Now()), DueOn: b.policy.DueDate()}
	adapters.DefaultLoans.Add(loan)
	fmt.Println("loan of", isbn, "to", memberID)
	adapters.ConsoleNotifier{}.Send(memberID, "Due back on "+loan.DueOn.Format(time.DateOnly))
	return loan, nil
}
