package quorum

import (
	"errors"
	"fmt"
	"slices"
)

// Store is the coordinator of a leaderless store with N replicas, write quorum W and read
// quorum R.
type Store struct {
	replicas             []*Replica
	w, r                 int
	lastVersion, repairs int
}

// NewStore returns a coordinator over these replicas.
func NewStore(replicas []*Replica, w, r int) (*Store, error) {
	if n := len(replicas); w < 1 || w > n || r < 1 || r > n {
		return nil, errors.New("need N >= 1 and 1 <= W, R <= N")
	}
	return &Store{replicas: slices.Clone(replicas), w: w, r: r}, nil
}

// Overlapping is true when every read quorum overlaps every write quorum (W + R > N).
func (s *Store) Overlapping() bool {
	return s.w+s.r > len(s.replicas)
}

// Put writes to every reachable replica; it fails with fewer than W acknowledgements.
func (s *Store) Put(key, value string) (version int, err error) {
	s.lastVersion++
	acks := 0
	for _, replica := range s.replicas {
		if replica.Write(key, Versioned{value, s.lastVersion}) == nil {
			acks++
		}
	}
	if acks < s.w {
		return 0, fmt.Errorf("write of %s, %d of %d acknowledgements: %w", key, acks, s.w, ErrQuorumNotReached)
	}
	return s.lastVersion, nil
}

// Get reads R replicas, returns the newest value and repairs the stale ones.
func (s *Store) Get(key string) (value string, found bool, err error) {
	type answer struct {
		replica   *Replica
		versioned Versioned // version 0 when the replica had nothing
	}
	var answers []answer
	var newest Versioned
	for _, replica := range s.replicas {
		if len(answers) == s.r {
			break
		}
		versioned, _, err := replica.Read(key)
		if err != nil {
			continue // try the next replica
		}
		answers = append(answers, answer{replica, versioned})
		if versioned.Version > newest.Version {
			newest = versioned
		}
	}
	if len(answers) < s.r {
		return "", false, fmt.Errorf("read of %s, %d of %d answers: %w", key, len(answers), s.r, ErrQuorumNotReached)
	}
	for _, a := range answers {
		if a.versioned.Version < newest.Version && a.replica.Write(key, newest) == nil {
			s.repairs++
		}
	}
	return newest.Value, newest.Version > 0, nil
}

// ReadRepairs counts the repair writes sent by reads so far.
func (s *Store) ReadRepairs() int {
	return s.repairs
}
