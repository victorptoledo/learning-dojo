// Package weights remembers how heavy each order is.
package weights

type Store struct {
	grams map[string]int
}

func NewStore() *Store {
	return &Store{grams: map[string]int{}}
}

func (s *Store) Record(orderID string, grams int) {
	s.grams[orderID] = grams
}

func (s *Store) WeightOf(orderID string) (int, bool) {
	grams, ok := s.grams[orderID]
	return grams, ok
}
