package graphql

import (
	"fmt"
	"slices"
)

type Author struct {
	ID      int64
	Name    string
	Country *string // nil when it is not known
}

type Book struct {
	ID       int64
	Title    string
	Year     int
	AuthorID int64
}

// Store is the data behind the schema. Every method is one round trip to the database. Ids that
// do not exist, and authors without books, are not in the answer. (A real store would also take a
// context and return errors.)
type Store interface {
	Books(first int) []Book
	BooksByIDs(ids []int64) map[int64]Book
	AuthorsByIDs(ids []int64) map[int64]Author
	BooksByAuthorIDs(ids []int64) map[int64][]Book
}

// InMemoryStore records every call in Calls, such as "AuthorsByIDs [1 2]".
type InMemoryStore struct {
	AllBooks   []Book // by ID
	AllAuthors []Author
	Calls      []string
}

func (s *InMemoryStore) record(method string, ids []int64) {
	s.Calls = append(s.Calls, fmt.Sprintf("%s %v", method, slices.Sorted(slices.Values(ids))))
}

func (s *InMemoryStore) Books(first int) []Book {
	s.Calls = append(s.Calls, fmt.Sprintf("Books %d", first))
	return s.AllBooks[:min(first, len(s.AllBooks))]
}

func (s *InMemoryStore) BooksByIDs(ids []int64) map[int64]Book {
	s.record("BooksByIDs", ids)
	found := map[int64]Book{}
	for _, book := range s.AllBooks {
		if slices.Contains(ids, book.ID) {
			found[book.ID] = book
		}
	}
	return found
}

func (s *InMemoryStore) AuthorsByIDs(ids []int64) map[int64]Author {
	s.record("AuthorsByIDs", ids)
	found := map[int64]Author{}
	for _, author := range s.AllAuthors {
		if slices.Contains(ids, author.ID) {
			found[author.ID] = author
		}
	}
	return found
}

func (s *InMemoryStore) BooksByAuthorIDs(ids []int64) map[int64][]Book {
	s.record("BooksByAuthorIDs", ids)
	found := map[int64][]Book{}
	for _, book := range s.AllBooks {
		if slices.Contains(ids, book.AuthorID) {
			found[book.AuthorID] = append(found[book.AuthorID], book)
		}
	}
	return found
}
