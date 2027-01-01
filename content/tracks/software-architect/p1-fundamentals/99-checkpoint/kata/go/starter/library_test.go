package dojo_test

import (
	"slices"
	"testing"
	"time"

	"dojo/library"
	"dojo/library/domain"
)

// outbox is a notifier that remembers what it was told.
type outbox struct{ sent []string }

func (o *outbox) Send(memberID, message string) {
	o.sent = append(o.sent, memberID+": "+message)
}

func day(year int, month time.Month, d int) time.Time {
	return time.Date(year, month, d, 0, 0, 0, 0, time.UTC)
}

func TestALoanIsDueInTwoWeeksAndTheMemberIsTold(t *testing.T) {
	told := &outbox{}
	lib := library.New(func() time.Time { return time.Date(2026, time.March, 1, 10, 0, 0, 0, time.UTC) }, told)
	lib.Books.Add(domain.Book{ISBN: "978-0", Title: "Domain-Driven Design"})
	loan, err := lib.BorrowBook.Borrow("ada", "978-0")
	if err != nil || !loan.DueOn.Equal(day(2026, time.March, 15)) {
		t.Errorf("Borrow = %v, %v; want a loan due on 2026-03-15", loan, err)
	}
	if !slices.Equal(told.sent, []string{"ada: Due back on 2026-03-15"}) {
		t.Errorf("sent %q", told.sent)
	}
}
