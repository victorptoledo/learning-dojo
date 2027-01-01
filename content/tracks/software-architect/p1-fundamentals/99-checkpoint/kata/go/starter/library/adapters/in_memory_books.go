package adapters

import (
	"dojo/library/domain"
)

// InMemoryBooks is a driven adapter: the catalogue, in memory.
type InMemoryBooks struct {
	books map[string]domain.Book
}

func NewInMemoryBooks() *InMemoryBooks {
	return &InMemoryBooks{books: map[string]domain.Book{}}
}

func (b *InMemoryBooks) Add(book domain.Book) {
	b.books[book.ISBN] = book
}

func (b *InMemoryBooks) Find(isbn string) (domain.Book, bool) {
	book, ok := b.books[isbn]
	return book, ok
}
