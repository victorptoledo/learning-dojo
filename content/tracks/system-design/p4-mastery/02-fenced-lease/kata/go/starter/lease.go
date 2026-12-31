package lease

import (
	"errors"
	"time"
)

// Lease lets its owner act until ExpiresAt; the owner stamps its writes with Token.
type Lease struct {
	Owner     string
	Token     int
	ExpiresAt time.Time
}

// ErrStaleToken is what the store returns when a write carries a token older than one it has
// already seen.
var ErrStaleToken = errors.New("stale token")
