// Package checker is an explicit-state model checker for small concurrent programs.
package checker

import (
	"errors"
	"fmt"
	"maps"
	"slices"
)

// Validate rejects unknown variables, unknown comparisons and bad jump targets.
func Validate(threads []Thread, shared map[string]int) error {
	for t, code := range threads {
		for i, instr := range code {
			if err := validateInstr(instr, len(code), shared); err != nil {
				return fmt.Errorf("thread %d, instruction %d: %w", t, i, err)
			}
		}
	}
	return nil
}

// InitialState returns the state before any thread runs.
func InitialState(threads []Thread, shared map[string]int) State {
	state := State{
		PCs:       make([]int, len(threads)),
		Registers: make([]map[string]int, len(threads)),
		Shared:    map[string]int{},
		Holders:   map[string]int{},
	}
	for t := range threads {
		state.Registers[t] = map[string]int{}
	}
	maps.Copy(state.Shared, shared)
	return state
}

// Enabled returns the threads that can take a step: not finished, and not waiting for a lock.
func Enabled(threads []Thread, state State) []int {
	var ready []int
	for t, code := range threads {
		if state.PCs[t] == len(code) {
			continue
		}
		if lock, isLock := code[state.PCs[t]].(Lock); isLock {
			if _, held := state.Holders[lock.Name]; held {
				continue
			}
		}
		ready = append(ready, t)
	}
	return ready
}

// Step returns the state after one atomic step of a thread. It does not change the given state.
func Step(threads []Thread, state State, thread int) (State, error) {
	next := State{
		PCs:       slices.Clone(state.PCs),
		Registers: slices.Clone(state.Registers),
		Shared:    maps.Clone(state.Shared),
		Holders:   maps.Clone(state.Holders),
	}
	registers := maps.Clone(state.Registers[thread])
	next.Registers[thread] = registers
	next.PCs[thread]++

	value := func(operand Operand) int {
		if register, isRegister := operand.(Reg); isRegister {
			return registers[string(register)]
		}
		return int(operand.(Lit))
	}
	switch i := threads[thread][state.PCs[thread]].(type) {
	case Load:
		registers[i.Register] = next.Shared[i.Variable]
	case Store:
		next.Shared[i.Variable] = value(i.Operand)
	case Assign:
		registers[i.Register] = value(i.Operand)
	case Add:
		registers[i.Register] += value(i.Operand)
	case Cas:
		swapped := 0
		if next.Shared[i.Variable] == value(i.Expected) {
			next.Shared[i.Variable] = value(i.Replacement)
			swapped = 1
		}
		registers[i.Register] = swapped
	case Lock:
		next.Holders[i.Name] = thread
	case Unlock:
		if holder, held := next.Holders[i.Name]; !held || holder != thread {
			return State{}, fmt.Errorf("%w: thread %d unlocks %s, which it does not hold", ErrProgram, thread, i.Name)
		}
		delete(next.Holders, i.Name)
	case Jump:
		next.PCs[thread] = i.Target
	case JumpIf:
		if holds(registers[i.Register], i.Comparison, value(i.Operand)) {
			next.PCs[thread] = i.Target
		}
	}
	return next, nil
}

// IsFinal reports whether every thread has finished.
func IsFinal(threads []Thread, state State) bool {
	for t, code := range threads {
		if state.PCs[t] < len(code) {
			return false
		}
	}
	return true
}

// Replay runs a schedule from the initial state; each thread in it must be enabled.
func Replay(threads []Thread, shared map[string]int, schedule Schedule) (State, error) {
	state := InitialState(threads, shared)
	for _, thread := range schedule {
		if !slices.Contains(Enabled(threads, state), thread) {
			return State{}, fmt.Errorf("thread %d cannot run now", thread)
		}
		var err error
		if state, err = Step(threads, state, thread); err != nil {
			return State{}, err
		}
	}
	return state, nil
}

// MutualExclusion returns an invariant: at most one thread is at a Critical instruction.
func MutualExclusion(threads []Thread) func(State) bool {
	return func(state State) bool {
		inside := 0
		for t, code := range threads {
			if state.PCs[t] < len(code) && code[state.PCs[t]] == (Critical{}) {
				inside++
			}
		}
		return inside <= 1
	}
}

// Explore visits every reachable state once and reports shortest schedules to problems.
func Explore(threads []Thread, shared map[string]int, invariant func(State) bool, maxStates int) (Report, error) {
	if err := Validate(threads, shared); err != nil {
		return Report{}, err
	}
	var report Report
	arrivals := map[string]arrival{}
	var queue []State

	// admit checks a state when it is first reached, so the schedules found are shortest.
	admit := func(state State, key string, from arrival) error {
		if report.States == maxStates {
			return fmt.Errorf("%w: more than %d", ErrTooManyStates, maxStates)
		}
		report.States++
		arrivals[key] = from
		queue = append(queue, state)
		if report.Violation == nil && invariant != nil && !invariant(state) {
			report.Violation = scheduleTo(arrivals, key)
		}
		if IsFinal(threads, state) {
			report.Finals = append(report.Finals, state)
		} else if report.Deadlock == nil && len(Enabled(threads, state)) == 0 {
			report.Deadlock = scheduleTo(arrivals, key)
		}
		return nil
	}

	start := InitialState(threads, shared)
	if err := admit(start, start.Key(), arrival{}); err != nil {
		return Report{}, err
	}
	for len(queue) > 0 {
		state := queue[0]
		queue = queue[1:]
		from := state.Key()
		for _, thread := range Enabled(threads, state) {
			successor, err := Step(threads, state, thread)
			if errors.Is(err, ErrProgram) {
				if report.Violation == nil {
					report.Violation = scheduleTo(arrivals, from)
					*report.Violation = append(*report.Violation, thread)
				}
				continue
			}
			key := successor.Key()
			if _, known := arrivals[key]; known {
				continue
			}
			// checks maxStates, stores the arrival, looks for problems, adds to the queue
			if err := admit(successor, key, arrival{from, thread}); err != nil {
				return Report{}, err
			}
		}
	}
	return report, nil
}

// An arrival is how a state was first reached: the key of the state before and the thread that
// took the step. The initial state has an empty key.
type arrival struct {
	from   string
	thread int
}

func scheduleTo(arrivals map[string]arrival, key string) *Schedule {
	var schedule Schedule
	for a := arrivals[key]; a.from != ""; a = arrivals[a.from] {
		schedule = append(schedule, a.thread)
	}
	slices.Reverse(schedule)
	return &schedule
}

func validateInstr(instr Instr, length int, shared map[string]int) error {
	variable := func(name string) error {
		if _, known := shared[name]; !known {
			return fmt.Errorf("unknown variable %s", name)
		}
		return nil
	}
	target := func(target int) error {
		if target < 0 || target > length {
			return fmt.Errorf("jump target %d is outside the thread", target)
		}
		return nil
	}
	switch i := instr.(type) {
	case Load:
		return variable(i.Variable)
	case Store:
		return variable(i.Variable)
	case Cas:
		return variable(i.Variable)
	case Jump:
		return target(i.Target)
	case JumpIf:
		if !slices.Contains([]Comparison{Equal, NotEqual, Less, GreaterOrEqual}, i.Comparison) {
			return fmt.Errorf("unknown comparison %q", i.Comparison)
		}
		return target(i.Target)
	}
	return nil
}

func holds(a int, comparison Comparison, b int) bool {
	switch comparison {
	case Equal:
		return a == b
	case NotEqual:
		return a != b
	case Less:
		return a < b
	default:
		return a >= b
	}
}
