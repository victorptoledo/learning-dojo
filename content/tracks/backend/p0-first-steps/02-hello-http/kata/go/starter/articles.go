package articles

import (
	"sync"
)

// Article is an article; Version grows by one on every change.
type Article struct {
	ID      int64  `json:"id"`
	Title   string `json:"title"`
	Body    string `json:"body"`
	Version int    `json:"version"`
}

// ArticleUpdate is what a client sends to change an article.
type ArticleUpdate struct {
	Title string `json:"title"`
	Body  string `json:"body"`
}

// Store keeps the articles in memory. Written for you.
type Store struct {
	mu       sync.Mutex
	articles map[int64]Article
}

// NewStore returns a store with two articles.
func NewStore() *Store {
	return &Store{articles: map[int64]Article{
		1: {1, "Hello, HTTP", "Methods, status codes and headers.", 1},
		2: {2, "Caching", "ETag and Cache-Control.", 1},
	}}
}

// Find returns an article, or false if there is no such article.
func (s *Store) Find(id int64) (Article, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	article, ok := s.articles[id]
	return article, ok
}

// Update saves a new version of the article and returns it.
func (s *Store) Update(current Article, update ArticleUpdate) Article {
	s.mu.Lock()
	defer s.mu.Unlock()
	changed := Article{current.ID, update.Title, update.Body, current.Version + 1}
	s.articles[current.ID] = changed
	return changed
}
