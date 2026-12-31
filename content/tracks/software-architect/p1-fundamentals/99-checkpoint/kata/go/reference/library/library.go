// Package library is the composition root: the one place that knows the adapters.
package library

import (
	"time"

	"dojo/library/adapters"
	"dojo/library/application"
	"dojo/library/domain"
)

// Library is the wired library. Do not change it.
type Library struct {
	BorrowBook *application.BorrowBook
	ReturnBook *application.ReturnBook
	Books      *adapters.InMemoryBooks
}

// New wires a library that asks now for the time.
func New(now func() time.Time, notifier domain.Notifier) *Library {
	books, loans := adapters.NewInMemoryBooks(), &adapters.InMemoryLoans{}
	return &Library{
		BorrowBook: application.NewBorrowBook(books, loans, notifier, now),
		ReturnBook: application.NewReturnBook(loans, notifier, now),
		Books:      books,
	}
}
