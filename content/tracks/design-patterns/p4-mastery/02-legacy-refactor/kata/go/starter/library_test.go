// Characterisation tests: they pin today's behaviour, so they pass before and after the
// refactoring. Keep them green after every small step.
package library_test

import (
	"slices"
	"testing"
	"time"

	"dojo/library"
)

var day = time.Date(2026, 1, 5, 0, 0, 0, 0, time.UTC)

func newLibrary(t *testing.T) *library.LibraryService {
	t.Helper()
	lib := library.NewLibraryService()
	for _, err := range []error{
		lib.AddBook("111", "Dune"),
		lib.AddBook("222", "Emma"),
		lib.AddMember("sam", "student"),
		lib.AddMember("pat", "staff"),
		lib.AddMember("gus", "guest"),
	} {
		if err != nil {
			t.Fatal(err)
		}
	}
	return lib
}

func TestLoanPeriodsDependOnTheMemberType(t *testing.T) {
	lib := newLibrary(t)
	if due, _ := lib.Borrow("sam", "111", day); !due.Equal(day.AddDate(0, 0, 14)) {
		t.Errorf("student due %v", due)
	}
	if due, _ := lib.Borrow("gus", "222", day); !due.Equal(day.AddDate(0, 0, 7)) {
		t.Errorf("guest due %v", due)
	}
	want := []string{`sam: you borrowed "Dune", due 2026-01-19`, `gus: you borrowed "Emma", due 2026-01-12`}
	if !slices.Equal(lib.Outbox(), want) {
		t.Errorf("outbox %q", lib.Outbox())
	}
}

func TestLateReturnsCostByMemberType(t *testing.T) {
	lib := newLibrary(t)
	_, _ = lib.Borrow("sam", "111", day)
	if fee, _ := lib.GiveBack("sam", "111", day.AddDate(0, 0, 17)); fee != 30 {
		t.Errorf("student fee %d", fee)
	}
	_, _ = lib.Borrow("gus", "111", day)
	if fee, _ := lib.GiveBack("gus", "111", day.AddDate(0, 0, 10)); fee != 150 {
		t.Errorf("guest fee %d", fee)
	}
	if fines, _ := lib.Fines("sam"); fines != 30 {
		t.Errorf("fines %d", fines)
	}
	if last := lib.Outbox()[len(lib.Outbox())-1]; last != `gus: "Dune" was 3 days late, fee 1.50` {
		t.Errorf("last message %q", last)
	}
}

func TestTheOverdueReportListsLateLoans(t *testing.T) {
	lib := newLibrary(t)
	_, _ = lib.Borrow("gus", "111", day)
	_, _ = lib.Borrow("pat", "222", day)
	if got := lib.OverdueReport(day.AddDate(0, 0, 15)); got != "Overdue on 2026-01-20:\n- gus Dune (8 days)" {
		t.Errorf("report %q", got)
	}
	if got := lib.OverdueReport(day); got != "Nothing overdue" {
		t.Errorf("report %q", got)
	}
	if _, err := lib.Borrow("sam", "111", day); err == nil {
		t.Errorf("a book on loan was lent again")
	}
}
