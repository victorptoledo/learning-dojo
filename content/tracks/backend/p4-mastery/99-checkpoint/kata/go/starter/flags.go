package checkout

import (
	"sync"
)

// SagaCheckout is the name of the flag for the new checkout.
const SagaCheckout = "saga-checkout"

// Flag is on for Percent% of the users, and always on for the users in Allow.
type Flag struct {
	Percent int
	Allow   []string
}

// FlagStore has the feature flags, as a flag service would hold them. Operators change them at run
// time.
type FlagStore struct {
	mu    sync.Mutex
	flags map[string]Flag
}

func NewFlagStore() *FlagStore { return &FlagStore{flags: map[string]Flag{SagaCheckout: {}}} }

func (f *FlagStore) Get(name string) (Flag, bool) {
	f.mu.Lock()
	defer f.mu.Unlock()
	flag, ok := f.flags[name]
	return flag, ok
}

func (f *FlagStore) Set(name string, percent int, allow ...string) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.flags[name] = Flag{percent, allow}
}
