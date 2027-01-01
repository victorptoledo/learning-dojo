package statements

import (
	"net/http"
	"time"
)

// New connects the parts of one instance of the API.
func New(store *Store, provider RateProvider, now func() time.Time, sleep Sleep) http.Handler {
	retry := RetryPolicy{MaxAttempts: 3, InitialDelay: 100 * time.Millisecond, Multiplier: 2, MaxDelay: time.Second}
	breaker := NewCircuitBreaker(5, 30*time.Second, now)
	rates := &ResilientRates{provider, retry, breaker, sleep, store}
	return NewHandler(&AccountService{store, &EntrySearch{store.DB}, rates}, NewSloTracker(now))
}
