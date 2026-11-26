package library

import (
	"cmp"
	"fmt"
	"slices"
	"strings"
	"time"
)

// renderOverdue is the overdue report, on its own: it only reads loans.
func renderOverdue(loans []Loan, today time.Time) string {
	late := slices.DeleteFunc(slices.Clone(loans), func(loan Loan) bool { return loan.DaysLate(today) == 0 })
	if len(late) == 0 {
		return "Nothing overdue"
	}
	slices.SortFunc(late, func(a, b Loan) int {
		return cmp.Or(cmp.Compare(a.Member.ID, b.Member.ID), cmp.Compare(a.Book.ISBN, b.Book.ISBN))
	})
	lines := make([]string, 0, len(late))
	for _, loan := range late {
		lines = append(lines, fmt.Sprintf("%s %s (%d days)", loan.Member.ID, loan.Book.Title, loan.DaysLate(today)))
	}
	return "Overdue on " + today.Format(time.DateOnly) + ":\n- " + strings.Join(lines, "\n- ")
}
