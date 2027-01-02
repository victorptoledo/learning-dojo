package checker_test

import (
	"slices"
	"testing"

	"dojo/checker"
)

var (
	increment = checker.Thread{checker.Load{"r", "x"}, checker.Add{"r", checker.Lit(1)}, checker.Store{"x", checker.Reg("r")}}
	threads   = []checker.Thread{increment, increment}
)

func TestOneStepOfOneThread(t *testing.T) {
	start := checker.InitialState(threads, map[string]int{"x": 7})
	after, err := checker.Step(threads, start, 1)
	if err != nil {
		t.Fatal(err)
	}
	if !slices.Equal(after.PCs, []int{0, 1}) || after.Registers[1]["r"] != 7 {
		t.Errorf("after one step of thread 1: %+v", after)
	}
	if !slices.Equal(start.PCs, []int{0, 0}) {
		t.Errorf("Step changed the given state: %+v", start)
	}
	if got := checker.Enabled(threads, after); !slices.Equal(got, []int{0, 1}) {
		t.Errorf("Enabled = %v, want [0 1]", got)
	}
}

func TestCountPlusPlusLosesUpdates(t *testing.T) {
	report, err := checker.Explore(threads, map[string]int{"x": 0}, nil, 100_000)
	if err != nil {
		t.Fatal(err)
	}
	if got := report.FinalValues("x"); !slices.Equal(got, []int{1, 2}) || report.Deadlock != nil {
		t.Errorf("final values of x = %v, deadlock %v; want [1 2] and no deadlock", got, report.Deadlock)
	}
}
