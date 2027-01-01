package lease

import (
	"errors"
	"sync"
	"time"
)

// Manager hands out expiring leases with strictly increasing fencing tokens.
type Manager struct {
	duration time.Duration
	now      func() time.Time

	mu        sync.Mutex
	live      Lease // the zero Lease has already expired
	lastToken int
}

// NewManager returns a manager without a live lease.
func NewManager(leaseDuration time.Duration, now func() time.Time) (*Manager, error) {
	if leaseDuration <= 0 {
		return nil, errors.New("a lease must last a positive time")
	}
	return &Manager{duration: leaseDuration, now: now}, nil
}

// TryAcquire returns a new lease with the next token, or false while any lease is live.
func (m *Manager) TryAcquire(owner string) (Lease, bool) {
	m.mu.Lock()
	defer m.mu.Unlock()
	now := m.now()
	if now.Before(m.live.ExpiresAt) {
		return Lease{}, false
	}
	m.lastToken++
	m.live = Lease{Owner: owner, Token: m.lastToken, ExpiresAt: now.Add(m.duration)}
	return m.live, true
}

// Renew extends the live lease and keeps its token.
func (m *Manager) Renew(lease Lease) (Lease, bool) {
	m.mu.Lock()
	defer m.mu.Unlock()
	now := m.now()
	if !m.isCurrent(lease, now) {
		return Lease{}, false
	}
	m.live.ExpiresAt = now.Add(m.duration)
	return m.live, true
}

// Release ends the live lease; it returns false when lease is not the live one.
func (m *Manager) Release(lease Lease) bool {
	m.mu.Lock()
	defer m.mu.Unlock()
	if !m.isCurrent(lease, m.now()) {
		return false
	}
	m.live = Lease{}
	return true
}

// Current returns the live lease, if any.
func (m *Manager) Current() (Lease, bool) {
	m.mu.Lock()
	defer m.mu.Unlock()
	if !m.now().Before(m.live.ExpiresAt) {
		return Lease{}, false
	}
	return m.live, true
}

// IsSafeToAct is true only for the live lease, and only until margin before it expires.
func (m *Manager) IsSafeToAct(lease Lease, margin time.Duration) bool {
	m.mu.Lock()
	defer m.mu.Unlock()
	now := m.now()
	return m.isCurrent(lease, now) && now.Before(m.live.ExpiresAt.Add(-margin))
}

// isCurrent needs the mutex.
func (m *Manager) isCurrent(lease Lease, now time.Time) bool {
	return m.live.Token == lease.Token && now.Before(m.live.ExpiresAt)
}
