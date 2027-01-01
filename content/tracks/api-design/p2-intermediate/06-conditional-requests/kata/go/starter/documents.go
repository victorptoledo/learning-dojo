package documents

import (
	"errors"
	"fmt"
	"strings"
	"sync"
	"time"
)

// DocumentRequest is the new content of a document.
type DocumentRequest struct {
	Title string `json:"title"`
	Body  string `json:"body"`
}

// Document is a document. The version goes up by one on every change; UpdatedAt has whole seconds.
type Document struct {
	ID        string    `json:"id"`
	Title     string    `json:"title"`
	Body      string    `json:"body"`
	Version   int64     `json:"version"`
	UpdatedAt time.Time `json:"updatedAt"`
}

var (
	// ErrNotFound: 404.
	ErrNotFound = errors.New("the document does not exist")
	// ErrPreconditionRequired: 428, a change was sent without If-Match.
	ErrPreconditionRequired = errors.New("send If-Match with the ETag you last read, so a change cannot overwrite another one")
	// ErrPreconditionFailed: 412, the document is not the one the client read.
	ErrPreconditionFailed = errors.New("the document changed since you read it; read it again and reapply your change")
	// ErrInvalid: 400.
	ErrInvalid = errors.New("send a title that is not blank, and a body, as JSON")
)

// Store holds the documents, in memory. Written for you.
type Store struct {
	mu        sync.Mutex
	documents map[string]Document
	nextID    int
}

// NewStore returns a store with "readme", "changelog" and "license" (version 1, updated
// 2026-04-01T12:00:00Z).
func NewStore() *Store {
	store := &Store{documents: map[string]Document{}, nextID: 1}
	for _, id := range []string{"readme", "changelog", "license"} {
		store.documents[id] = Document{
			ID: id, Title: strings.ToUpper(id), Body: "The " + id + ".", Version: 1,
			UpdatedAt: time.Date(2026, time.April, 1, 12, 0, 0, 0, time.UTC),
		}
	}
	return store
}

func (s *Store) Get(id string) (Document, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	document, ok := s.documents[id]
	if !ok {
		return Document{}, ErrNotFound
	}
	return document, nil
}

func (s *Store) Create(request DocumentRequest) Document {
	s.mu.Lock()
	defer s.mu.Unlock()
	document := Document{fmt.Sprintf("doc-%d", s.nextID), request.Title, request.Body, 1, now()}
	s.nextID++
	s.documents[document.ID] = document
	return document
}

// Replace changes the document, unless it is no longer the one you read. The version goes up by
// one, and UpdatedAt moves forward by at least a second.
func (s *Store) Replace(read Document, request DocumentRequest) (Document, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.documents[read.ID] != read {
		return Document{}, ErrPreconditionFailed
	}
	changed := Document{read.ID, request.Title, request.Body, read.Version + 1, now()}
	if soonest := read.UpdatedAt.Add(time.Second); changed.UpdatedAt.Before(soonest) {
		changed.UpdatedAt = soonest
	}
	s.documents[read.ID] = changed
	return changed, nil
}

// Delete deletes the document, unless it is no longer the one you read.
func (s *Store) Delete(read Document) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.documents[read.ID] != read {
		return ErrPreconditionFailed
	}
	delete(s.documents, read.ID)
	return nil
}

func now() time.Time { return time.Now().UTC().Truncate(time.Second) }
