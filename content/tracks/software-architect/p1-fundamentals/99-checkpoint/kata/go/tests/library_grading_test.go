package dojo_test

import (
	"errors"
	"reflect"
	"slices"
	"testing"
	"time"

	"dojo/library"
	"dojo/library/adapters"
	"dojo/library/domain"
)

// world is a library with five books, a clock the test moves and a notifier it reads.
type world struct {
	outbox
	t   *testing.T
	now time.Time
	lib *library.Library
}

func newWorld(t *testing.T) *world {
	w := &world{t: t, now: time.Date(2026, time.March, 1, 10, 0, 0, 0, time.UTC)}
	w.lib = library.New(func() time.Time { return w.now }, w)
	for _, isbn := range []string{"b1", "b2", "b3", "b4", "b5"} {
		w.lib.Books.Add(domain.Book{ISBN: isbn, Title: "Book " + isbn})
	}
	return w
}

func (w *world) advance(days int) { w.now = w.now.AddDate(0, 0, days) }

func (w *world) borrow(memberID, isbn string) domain.Loan {
	w.t.Helper()
	loan, err := w.lib.BorrowBook.Borrow(memberID, isbn)
	if err != nil {
		w.t.Fatalf("Borrow(%s, %s): %v", memberID, isbn, err)
	}
	return loan
}

func (w *world) refuses(memberID, isbn, reason string) {
	w.t.Helper()
	_, err := w.lib.BorrowBook.Borrow(memberID, isbn)
	if refused, ok := errors.AsType[domain.LoanRefusedError](err); !ok || refused.Reason != reason {
		w.t.Errorf("Borrow(%s, %s) = %v, want a refusal: %s", memberID, isbn, err, reason)
	}
}

func (w *world) givesBack(isbn string, wantFee int64) {
	w.t.Helper()
	if fee, err := w.lib.ReturnBook.GiveBack(isbn); err != nil || fee != wantFee {
		w.t.Errorf("GiveBack(%s) = %d, %v; want %d", isbn, fee, err, wantFee)
	}
}

func TestStructureTheCoreUsesNothingOutsideIt(t *testing.T) {
	graph := gradingScan("dojo/library")
	if graph["dojo/library/domain"] == nil {
		t.Fatal("the scan found no domain package")
	}
	forbidden := map[string][]string{
		"dojo/library/domain":      {"dojo/library/application", "dojo/library/adapters", "dojo/library", "ambient"},
		"dojo/library/application": {"dojo/library/adapters", "dojo/library", "ambient"},
	}
	for pkg, names := range forbidden {
		for _, used := range graph[pkg] {
			if slices.Contains(names, used) {
				t.Errorf("%s still uses %s", pkg, used)
			}
		}
	}
}

func TestThePortsAreInterfacesTheAdaptersProvide(t *testing.T) {
	var _ domain.Books = adapters.NewInMemoryBooks()
	var _ domain.Loans = &adapters.InMemoryLoans{}
	var _ domain.Notifier = adapters.ConsoleNotifier{}
	for _, port := range []reflect.Type{reflect.TypeFor[domain.Books](), reflect.TypeFor[domain.Loans](), reflect.TypeFor[domain.Notifier]()} {
		if port.Kind() != reflect.Interface {
			t.Errorf("%s should be an interface", port)
		}
	}
}

func TestTwoLibrariesDoNotShareLoans(t *testing.T) {
	newWorld(t).borrow("ada", "b1")
	newWorld(t).borrow("bob", "b1")
}

func TestALoanRunsFourteenDaysFromTheClock(t *testing.T) {
	w := newWorld(t)
	want := domain.Loan{ISBN: "b1", MemberID: "ada", BorrowedOn: day(2026, time.March, 1), DueOn: day(2026, time.March, 15)}
	if got := w.borrow("ada", "b1"); got != want {
		t.Errorf("loan = %v, want %v", got, want)
	}
	if !slices.Equal(w.sent, []string{"ada: Due back on 2026-03-15"}) {
		t.Errorf("sent %q", w.sent)
	}
}

func TestUnknownAndLentBooksAreRefused(t *testing.T) {
	w := newWorld(t)
	if _, err := w.lib.BorrowBook.Borrow("ada", "nope"); err == nil || err.Error() != "unknown book nope" {
		t.Errorf("borrowing an unknown book returned %v", err)
	}
	w.borrow("ada", "b1")
	w.refuses("bob", "b1", "already on loan: b1")
}

func TestAFourthLoanIsRefused(t *testing.T) {
	w := newWorld(t)
	w.borrow("ada", "b1")
	w.borrow("ada", "b2")
	w.borrow("ada", "b3")
	w.refuses("ada", "b4", "member has 3 loans")
	w.borrow("bob", "b4")
}

func TestAnOverdueLoanBlocksNewLoansBeforeTheCountDoes(t *testing.T) {
	w := newWorld(t)
	w.borrow("ada", "b1")
	w.advance(14)
	w.borrow("ada", "b2")
	w.borrow("ada", "b3")
	w.advance(1)
	w.refuses("ada", "b4", "member has an overdue loan")
}

func TestAnOnTimeReturnCostsNothingAndSendsNothing(t *testing.T) {
	w := newWorld(t)
	w.borrow("ada", "b1")
	w.advance(14)
	w.givesBack("b1", 0)
	if len(w.sent) != 1 {
		t.Errorf("sent %q, want only the due date", w.sent)
	}
	w.borrow("bob", "b1")
}

func TestALateReturnIsChargedAndTold(t *testing.T) {
	w := newWorld(t)
	w.borrow("ada", "b1")
	w.advance(17)
	w.givesBack("b1", 75)
	if w.sent[len(w.sent)-1] != "ada: Late fee: 75 cents" {
		t.Errorf("sent %q", w.sent)
	}
}

func TestTheLateFeeIsCapped(t *testing.T) {
	w := newWorld(t)
	w.borrow("ada", "b1")
	w.advance(200)
	w.givesBack("b1", 1000)
}

func TestReturningABookThatIsNotLentFails(t *testing.T) {
	if _, err := newWorld(t).lib.ReturnBook.GiveBack("b1"); err == nil || err.Error() != "not on loan: b1" {
		t.Errorf("GiveBack = %v", err)
	}
}

func TestThePolicyIsPure(t *testing.T) {
	policy, today := domain.LoanPolicy{}, day(2026, time.January, 10)
	if got := policy.DueDate(today); !got.Equal(day(2026, time.January, 24)) {
		t.Errorf("DueDate = %v", got)
	}
	if err := policy.CheckCanBorrow(nil, today); err != nil {
		t.Errorf("a member without loans was refused: %v", err)
	}
	late := domain.Loan{ISBN: "x", MemberID: "ada", BorrowedOn: day(2025, time.December, 1), DueOn: day(2025, time.December, 15)}
	if err := policy.CheckCanBorrow([]domain.Loan{late}, today); err == nil {
		t.Error("an overdue loan should be refused")
	}
}
