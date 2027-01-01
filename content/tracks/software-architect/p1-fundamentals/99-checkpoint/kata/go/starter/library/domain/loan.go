package domain

import (
	"time"
)

// Book is a book of the catalogue.
type Book struct{ ISBN, Title string }

// Loan is a book lent to a member. Its dates are days: see Day. Do not change it.
type Loan struct {
	ISBN, MemberID    string
	BorrowedOn, DueOn time.Time
}

// Day is the UTC date of t: midnight, UTC.
func Day(t time.Time) time.Time {
	year, month, day := t.UTC().Date()
	return time.Date(year, month, day, 0, 0, 0, 0, time.UTC)
}

func (l Loan) IsOverdue(today time.Time) bool {
	return today.After(l.DueOn)
}

// LateFeeCents is 25 cents per day after the due date, at most 1000.
func (l Loan) LateFeeCents(returnedOn time.Time) int64 {
	daysLate := int64(returnedOn.Sub(l.DueOn) / (24 * time.Hour))
	return min(1000, max(0, daysLate)*25)
}

// LoanRefusedError is a loan the library's rules do not allow.
type LoanRefusedError struct{ Reason string }

func (e LoanRefusedError) Error() string { return e.Reason }
