package adapters

import (
	"slices"

	"dojo/library/domain"
)

// DefaultLoans is the library's one list of loans.
var DefaultLoans = &InMemoryLoans{}

// InMemoryLoans is a driven adapter: the open loans, in memory. Its zero value is empty.
type InMemoryLoans struct {
	loans []domain.Loan
}

func (l *InMemoryLoans) ByMember(memberID string) []domain.Loan {
	var found []domain.Loan
	for _, loan := range l.loans {
		if loan.MemberID == memberID {
			found = append(found, loan)
		}
	}
	return found
}

func (l *InMemoryLoans) ByISBN(isbn string) (domain.Loan, bool) {
	at := slices.IndexFunc(l.loans, func(loan domain.Loan) bool { return loan.ISBN == isbn })
	if at < 0 {
		return domain.Loan{}, false
	}
	return l.loans[at], true
}

func (l *InMemoryLoans) Add(loan domain.Loan) {
	l.loans = append(l.loans, loan)
}

func (l *InMemoryLoans) Remove(isbn string) {
	l.loans = slices.DeleteFunc(l.loans, func(loan domain.Loan) bool { return loan.ISBN == isbn })
}
