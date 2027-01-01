package resilient

import (
	"errors"
)

var (
	// ErrTransient marks a failure worth retrying: a timeout, a dropped connection, a 503.
	// Wrap it: fmt.Errorf("charging the card: %w", ErrTransient).
	ErrTransient = errors.New("transient failure")
	// ErrCircuitOpen means that the call was not even attempted.
	ErrCircuitOpen = errors.New("circuit open")
)
