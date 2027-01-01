package quorum

import (
	"errors"
)

var (
	// ErrReplicaDown is what a replica returns when it cannot be reached.
	ErrReplicaDown = errors.New("replica down")
	// ErrQuorumNotReached means that fewer replicas than the quorum answered.
	ErrQuorumNotReached = errors.New("quorum not reached")
)

// Versioned is a value with the version the coordinator gave it; higher versions are newer.
type Versioned struct {
	Value   string
	Version int
}

// Replica is one in-memory replica. It keeps the highest version it was sent for each key.
type Replica struct {
	Down          bool
	Reads, Writes int
	data          map[string]Versioned
}

// NewReplica returns an empty replica that is up.
func NewReplica() *Replica { return &Replica{data: map[string]Versioned{}} }

func (r *Replica) Write(key string, versioned Versioned) error {
	if r.Down {
		return ErrReplicaDown
	}
	r.Writes++
	if versioned.Version > r.data[key].Version {
		r.data[key] = versioned
	}
	return nil
}

func (r *Replica) Read(key string) (versioned Versioned, found bool, err error) {
	if r.Down {
		return Versioned{}, false, ErrReplicaDown
	}
	r.Reads++
	versioned, found = r.data[key]
	return versioned, found, nil
}

// Stored is what the replica holds, even while down (for tests and debugging).
func (r *Replica) Stored(key string) Versioned { return r.data[key] }
