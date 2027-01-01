package lease

import (
	"fmt"
	"sync"
)

// FencedStore rejects writes from holders whose token has been superseded. The zero value is
// ready to use.
type FencedStore struct {
	mu      sync.Mutex
	data    map[string]string
	highest int
}

// Write stores the value, or returns ErrStaleToken and changes nothing.
func (s *FencedStore) Write(key, value string, token int) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	if token < s.highest {
		return fmt.Errorf("token %d is older than %d: %w", token, s.highest, ErrStaleToken)
	}
	if s.data == nil {
		s.data = map[string]string{}
	}
	s.highest = token
	s.data[key] = value
	return nil
}

// Read returns the stored value, and false when there is none.
func (s *FencedStore) Read(key string) (string, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	value, found := s.data[key]
	return value, found
}

// HighestToken is the highest token seen (0 before any write).
func (s *FencedStore) HighestToken() int {
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.highest
}
