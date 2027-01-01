package application

import (
	"fmt"
	"time"

	"dojo/library/domain"
)

// ReturnBook is the use case: a book comes back, maybe late.
type ReturnBook struct {
	loans    domain.Loans
	notifier domain.Notifier
	now      func() time.Time
}

func NewReturnBook(loans domain.Loans, notifier domain.Notifier, now func() time.Time) *ReturnBook {
	if now == nil {
		now = time.Now
	}
	return &ReturnBook{loans: loans, notifier: notifier, now: now}
}

func (r *ReturnBook) GiveBack(isbn string) (int64, error) {
	loan, ok := r.loans.ByISBN(isbn)
	if !ok {
		return 0, fmt.Errorf("not on loan: %s", isbn)
	}
	r.loans.Remove(isbn)
	fee := loan.LateFeeCents(domain.Day(r.now()))
	if fee > 0 {
		r.notifier.Send(loan.MemberID, fmt.Sprintf("Late fee: %d cents", fee))
	}
	return fee, nil
}
