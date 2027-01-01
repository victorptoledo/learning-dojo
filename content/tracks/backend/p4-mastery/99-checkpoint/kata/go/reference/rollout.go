package checkout

import (
	"hash/crc32"
	"slices"
)

// Rollout decides whether a flag is on for a user.
type Rollout struct {
	flags *FlagStore
}

func NewRollout(flags *FlagStore) *Rollout { return &Rollout{flags} }

// Enabled always gives the same user the same answer.
func (r *Rollout) Enabled(flag, user string) bool {
	rule, ok := r.flags.Get(flag)
	if !ok {
		return false
	}
	bucket := crc32.ChecksumIEEE([]byte(flag+":"+user)) % 100
	return slices.Contains(rule.Allow, user) || int(bucket) < rule.Percent
}
