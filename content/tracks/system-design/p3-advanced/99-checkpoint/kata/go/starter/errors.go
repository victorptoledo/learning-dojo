package replicated

import (
	"errors"
)

var (
	// ErrNodeDown is what the calls to a node that is down return.
	ErrNodeDown = errors.New("node down")
	// ErrLeaderUnavailable means that the partition needs its leader (or a new one) and has none
	// that can answer.
	ErrLeaderUnavailable = errors.New("no leader can answer")
	// ErrLostWrite means that the session saw a write that a failover lost: start a new session.
	ErrLostWrite = errors.New("a failover lost a write this session saw")
)
