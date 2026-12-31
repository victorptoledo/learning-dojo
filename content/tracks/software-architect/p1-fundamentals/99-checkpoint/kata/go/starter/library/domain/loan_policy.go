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

// LoanPolicy says who may borrow, and for how long.
type LoanPolicy struct{}

func (LoanPolicy) CheckCanBorrow(current []Loan) error {
	today := Day(time.Now())
	if slices.ContainsFunc(current, func(loan Loan) bool { return loan.IsOverdue(today) }) {
		return LoanRefusedError{Reason: "member has an overdue loan"}
	}
	if len(current) >= MaxLoans {
		return LoanRefusedError{Reason: fmt.Sprintf("member has %d loans", MaxLoans)}
	}
	return nil
}

func (LoanPolicy) DueDate() time.Time {
	return Day(time.Now()).AddDate(0, 0, LoanDays)
}
