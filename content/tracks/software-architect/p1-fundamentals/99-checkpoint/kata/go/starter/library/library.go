// Package library is the composition root: the one place that knows the adapters.
package library

import (
	"dojo/library/adapters"
	"dojo/library/application"
)

// Library is the wired library. Do not change it.
type Library struct {
	BorrowBook *application.BorrowBook
	ReturnBook *application.ReturnBook
	Books      *adapters.InMemoryBooks
}

// New wires a library.
func New() *Library {
	books := adapters.NewInMemoryBooks()
	return &Library{BorrowBook: application.NewBorrowBook(books), ReturnBook: &application.ReturnBook{}, Books: books}
}
