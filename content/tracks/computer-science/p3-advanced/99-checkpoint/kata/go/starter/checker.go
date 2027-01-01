// Package checker is an explicit-state model checker for small concurrent programs.
package checker

// Validate rejects unknown variables, unknown comparisons and bad jump targets.
func Validate(threads []Thread, shared map[string]int) error {
	panic("todo write Validate()")
}

// InitialState returns the state before any thread runs.
func InitialState(threads []Thread, shared map[string]int) State {
	panic("todo write InitialState()")
}

// Enabled returns the threads that can take a step: not finished, and not waiting for a lock.
func Enabled(threads []Thread, state State) []int {
	panic("todo write Enabled()")
}

// Step returns the state after one atomic step of a thread. It does not change the given state.
func Step(threads []Thread, state State, thread int) (State, error) {
	panic("todo write Step()")
}

// IsFinal reports whether every thread has finished.
func IsFinal(threads []Thread, state State) bool {
	panic("todo write IsFinal()")
}

// Replay runs a schedule from the initial state; each thread in it must be enabled.
func Replay(threads []Thread, shared map[string]int, schedule Schedule) (State, error) {
	panic("todo write Replay()")
}

// MutualExclusion returns an invariant: at most one thread is at a Critical instruction.
func MutualExclusion(threads []Thread) func(State) bool {
	panic("todo write MutualExclusion()")
}

// Explore visits every reachable state once and reports shortest schedules to problems.
func Explore(threads []Thread, shared map[string]int, invariant func(State) bool, maxStates int) (Report, error) {
	panic("todo write Explore()")
}
