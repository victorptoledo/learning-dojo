package domain

// Books is a driven port: the catalogue.
type Books interface {
	Find(isbn string) (Book, bool)
}

// Loans is a driven port: the open loans.
type Loans interface {
	ByMember(memberID string) []Loan
	ByISBN(isbn string) (Loan, bool)
	Add(loan Loan)
	Remove(isbn string)
}

// Notifier is a driven port: telling a member something.
type Notifier interface {
	Send(memberID, message string)
}
