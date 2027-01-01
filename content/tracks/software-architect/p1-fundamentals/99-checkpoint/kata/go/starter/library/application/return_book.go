package application

import (
	"fmt"
	"time"

	"dojo/library/adapters"
	"dojo/library/domain"
)

// ReturnBook is the use case: a book comes back, maybe late.
type ReturnBook struct{}

func (r *ReturnBook) GiveBack(isbn string) (int64, error) {
	loan, ok := adapters.DefaultLoans.ByISBN(isbn)
	if !ok {
		return 0, fmt.Errorf("not on loan: %s", isbn)
	}
	adapters.DefaultLoans.Remove(isbn)
	fee := loan.LateFeeCents(domain.Day(time.Now()))
	if fee > 0 {
		adapters.ConsoleNotifier{}.Send(loan.MemberID, fmt.Sprintf("Late fee: %d cents", fee))
	}
	return fee, nil
}
