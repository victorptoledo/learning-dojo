package lease

// FencedStore rejects writes from holders whose token has been superseded. The zero value is
// ready to use.
type FencedStore struct{}

// Write stores the value, or returns ErrStaleToken and changes nothing.
func (s *FencedStore) Write(key, value string, token int) error {
	panic("todo write")
}

// Read returns the stored value, and false when there is none.
func (s *FencedStore) Read(key string) (string, bool) {
	panic("todo read")
}

// HighestToken is the highest token seen (0 before any write).
func (s *FencedStore) HighestToken() int {
	panic("todo highest token")
}
