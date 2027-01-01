package canary

// RolloutController walks a progressive rollout step by step, driven by the verdicts on the canary.
type RolloutController struct {
}

// NewRolloutController checks the plan and keeps a copy of it.
func NewRolloutController(steps []int) (*RolloutController, error) {
	panic("todo check the plan and keep a copy of it")
}

// Percent is how much of the traffic the new release gets.
func (r *RolloutController) Percent() int {
	panic("todo return the current step, 0 at the start")
}

func (r *RolloutController) Finished() bool {
	panic("todo say if the rollout is at 100")
}

// Apply moves as the verdict says, and returns the new percentage.
func (r *RolloutController) Apply(verdict Verdict) (int, error) {
	panic("todo promote, hold or roll back")
}

// Reset starts again from zero, for a new release.
func (r *RolloutController) Reset() {
	panic("todo start again from zero")
}
