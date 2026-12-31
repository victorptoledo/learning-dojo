package domain

import (
	"fmt"
	"slices"
	"time"
)

const (
	MaxLoans = 3
	LoanDays = 14
)

// LoanPolicy says who may borrow, and for how long. It is pure: everything it needs comes in as
// arguments.
type LoanPolicy struct{}

func (LoanPolicy) CheckCanBorrow(current []Loan, today time.Time) error {
	if slices.ContainsFunc(current, func(loan Loan) bool { return loan.IsOverdue(today) }) {
		return LoanRefusedError{Reason: "member has an overdue loan"}
	}
	if len(current) >= MaxLoans {
		return LoanRefusedError{Reason: fmt.Sprintf("member has %d loans", MaxLoans)}
	}
	return nil
}

func (LoanPolicy) DueDate(borrowedOn time.Time) time.Time {
	return borrowedOn.AddDate(0, 0, LoanDays)
}
