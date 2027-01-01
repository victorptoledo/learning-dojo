package checkout

// Rollout decides whether a flag is on for a user.
type Rollout struct {
	flags *FlagStore
}

func NewRollout(flags *FlagStore) *Rollout { return &Rollout{flags} }

// Enabled always gives the same user the same answer.
func (r *Rollout) Enabled(flag, user string) bool {
	panic("todo look at the flag, its allow list and the bucket of the user")
}
