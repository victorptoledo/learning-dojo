package lease

import (
	"time"
)

// Manager hands out expiring leases with strictly increasing fencing tokens.
type Manager struct{}

// NewManager returns a manager without a live lease.
func NewManager(leaseDuration time.Duration, now func() time.Time) (*Manager, error) {
	panic("todo lease manager")
}

// TryAcquire returns a new lease with the next token, or false while any lease is live.
func (m *Manager) TryAcquire(owner string) (Lease, bool) {
	panic("todo try acquire")
}

// Renew extends the live lease and keeps its token.
func (m *Manager) Renew(lease Lease) (Lease, bool) {
	panic("todo renew")
}

// Release ends the live lease; it returns false when lease is not the live one.
func (m *Manager) Release(lease Lease) bool {
	panic("todo release")
}

// Current returns the live lease, if any.
func (m *Manager) Current() (Lease, bool) {
	panic("todo current")
}

// IsSafeToAct is true only for the live lease, and only until margin before it expires.
func (m *Manager) IsSafeToAct(lease Lease, margin time.Duration) bool {
	panic("todo is safe to act")
}
