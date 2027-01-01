package sharded

import (
	"errors"
)

// ErrShardUnavailable is what a shard returns when it cannot serve (a timeout, a refused connection).
var ErrShardUnavailable = errors.New("shard unavailable")

// ErrUnavailable is what the client returns when no replica of a key accepted a write.
var ErrUnavailable = errors.New("no replica available")

// Shard is one cache server. Put and Get may fail with ErrShardUnavailable.
type Shard interface {
	Put(key, value string) error
	Get(key string) (value string, found bool, err error)
	// Ping is the health check: true when the shard can serve again.
	Ping() bool
}
