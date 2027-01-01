package canary

import (
	"fmt"
	"slices"
)

// RolloutController walks a progressive rollout step by step, driven by the verdicts on the canary.
type RolloutController struct {
	steps      []int
	done       int // how many steps were reached
	rolledBack bool
}

// NewRolloutController checks the plan and keeps a copy of it.
func NewRolloutController(steps []int) (*RolloutController, error) {
	previous := 0
	for _, step := range steps {
		if step <= previous {
			return nil, fmt.Errorf("the steps must increase from 1 or more: %v", steps)
		}
		previous = step
	}
	if previous != 100 {
		return nil, fmt.Errorf("the last step must be 100: %v", steps)
	}
	return &RolloutController{steps: slices.Clone(steps)}, nil
}

// Percent is how much of the traffic the new release gets.
func (r *RolloutController) Percent() int {
	if r.done == 0 {
		return 0
	}
	return r.steps[r.done-1]
}

func (r *RolloutController) Finished() bool {
	return r.Percent() == 100
}

// Apply moves as the verdict says, and returns the new percentage.
func (r *RolloutController) Apply(verdict Verdict) (int, error) {
	switch verdict.Decision {
	case Promote:
		if r.rolledBack {
			return 0, ErrRolledBack
		}
		r.done = min(r.done+1, len(r.steps))
	case Rollback:
		r.done, r.rolledBack = 0, true
	}
	return r.Percent(), nil
}

// Reset starts again from zero, for a new release.
func (r *RolloutController) Reset() {
	r.done, r.rolledBack = 0, false
}
