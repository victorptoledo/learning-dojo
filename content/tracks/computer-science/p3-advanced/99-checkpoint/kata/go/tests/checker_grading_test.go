package checker_test

import (
	"errors"
	"fmt"
	"reflect"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/checker"
)

type values = map[string]int

var (
	one             = checker.Lit(1)
	zero            = checker.Lit(0)
	counter         = checker.Thread{checker.Load{"r", "x"}, checker.Add{"r", one}, checker.Store{"x", checker.Reg("r")}}
	lockedIncrement = slices.Concat(checker.Thread{checker.Lock{"m"}}, counter, checker.Thread{checker.Unlock{"m"}})
	casIncrement    = checker.Thread{
		checker.Load{"old", "x"},
		checker.Assign{"new", checker.Reg("old")},
		checker.Add{"new", one},
		checker.Cas{"ok", "x", checker.Reg("old"), checker.Reg("new")},
		checker.JumpIf{"ok", checker.Equal, zero, 0},
	}
	naiveLock = checker.Thread{
		checker.Load{"r", "busy"},
		checker.JumpIf{"r", checker.NotEqual, zero, 0},
		checker.Store{"busy", one},
		checker.Critical{},
		checker.Store{"busy", zero},
	}
)

func locksInOrder(first, second string) checker.Thread {
	return checker.Thread{
		checker.Lock{first}, checker.Lock{second}, checker.Critical{}, checker.Unlock{second}, checker.Unlock{first},
	}
}

func peterson(me, other int) checker.Thread {
	mine, theirs := fmt.Sprint("flag", me), fmt.Sprint("flag", other)
	return checker.Thread{
		checker.Store{mine, one},
		checker.Store{"turn", checker.Lit(other)},
		checker.Load{"f", theirs},
		checker.JumpIf{"f", checker.Equal, zero, 6},
		checker.Load{"t", "turn"},
		checker.JumpIf{"t", checker.NotEqual, checker.Lit(me), 2},
		checker.Critical{},
		checker.Store{mine, zero},
	}
}

func additions(count int) checker.Thread {
	return slices.Repeat(checker.Thread{checker.Add{"r", one}}, count)
}

func program(threads ...checker.Thread) []checker.Thread { return threads }

func check[T any](t *testing.T, what string, got, want T) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", what, got, want)
	}
}

func replay(t *testing.T, threads []checker.Thread, shared values, schedule ...int) checker.State {
	t.Helper()
	state, err := checker.Replay(threads, shared, schedule)
	if err != nil {
		t.Fatalf("Replay(%v): %v", schedule, err)
	}
	return state
}

func explore(t *testing.T, threads []checker.Thread, shared values, invariant func(checker.State) bool) checker.Report {
	t.Helper()
	report, err := checker.Explore(threads, shared, invariant, 100_000)
	if err != nil {
		t.Fatalf("Explore: %v", err)
	}
	return report
}

// describe writes a schedule that may be missing.
func describe(schedule *checker.Schedule) string {
	if schedule == nil {
		return "none"
	}
	return fmt.Sprint(*schedule)
}

// ---- instructions -------------------------------------------------------------------------

func TestInitialState(t *testing.T) {
	state := checker.InitialState(program(counter, counter, counter), values{"y": 7, "x": 1})
	check(t, "PCs", state.PCs, []int{0, 0, 0})
	check(t, "Shared", state.Shared, values{"x": 1, "y": 7})
	check(t, "r of thread 2", state.Registers[2]["r"], 0)
	check(t, "locks that are held", len(state.Holders), 0)
}

func TestLoadAddStore(t *testing.T) {
	threads := program(counter)
	before := replay(t, threads, values{"x": 41}, 0, 0)
	check(t, "r", before.Registers[0]["r"], 42)
	check(t, "Shared", before.Shared, values{"x": 41})
	after := replay(t, threads, values{"x": 41}, 0, 0, 0)
	check(t, "Shared", after.Shared, values{"x": 42})
	check(t, "IsFinal", checker.IsFinal(threads, after), true)
	check(t, "IsFinal", checker.IsFinal(threads, before), false)
}

func TestOperandsAreLiteralsOrRegisters(t *testing.T) {
	threads := program(checker.Thread{
		checker.Assign{"a", checker.Lit(5)},
		checker.Assign{"b", checker.Reg("a")},
		checker.Add{"b", checker.Reg("a")},
		checker.Store{"x", checker.Reg("b")},
		checker.Store{"y", checker.Lit(-3)},
		checker.Store{"z", checker.Reg("never set")},
	})
	state := replay(t, threads, values{"x": 0, "y": 0, "z": 9}, 0, 0, 0, 0, 0, 0)
	check(t, "b", state.Registers[0]["b"], 10)
	check(t, "Shared", state.Shared, values{"x": 10, "y": -3, "z": 0})
}

func TestCasSucceedsAndFails(t *testing.T) {
	threads := program(checker.Thread{
		checker.Cas{"ok", "x", zero, checker.Lit(9)}, checker.Cas{"again", "x", zero, checker.Lit(5)},
	})
	state := replay(t, threads, values{"x": 0}, 0, 0)
	check(t, "x", state.Shared["x"], 9)
	check(t, "registers", state.Registers[0], values{"ok": 1, "again": 0})
}

func TestConditionalJumps(t *testing.T) {
	for _, c := range []struct {
		comparison checker.Comparison
		value      int
		jumps      bool
	}{
		{checker.Equal, 3, true}, {checker.Equal, 4, false}, {checker.NotEqual, 4, true}, {checker.NotEqual, 3, false},
		{checker.Less, 4, true}, {checker.Less, 3, false}, {checker.GreaterOrEqual, 3, true}, {checker.GreaterOrEqual, 4, false},
	} {
		threads := program(checker.Thread{
			checker.Assign{"r", checker.Lit(3)},
			checker.JumpIf{"r", c.comparison, checker.Lit(c.value), 3},
			checker.Critical{},
			checker.Critical{},
		})
		want := 2
		if c.jumps {
			want = 3
		}
		check(t, fmt.Sprintf("pc after 3 %s %d", c.comparison, c.value), replay(t, threads, nil, 0, 0).PCs[0], want)
	}
}

func TestAJumpCanFinishTheThread(t *testing.T) {
	threads := program(
		checker.Thread{checker.Jump{2}, checker.Critical{}},
		checker.Thread{
			checker.Assign{"a", one}, checker.Assign{"b", one}, checker.JumpIf{"a", checker.Equal, checker.Reg("b"), 4}, checker.Critical{},
		},
	)
	check(t, "IsFinal", checker.IsFinal(threads, replay(t, threads, nil, 0, 1, 1, 1)), true)
}

func TestALockBlocksOtherThreadsOnlyWhileHeld(t *testing.T) {
	threads := program(checker.Thread{checker.Lock{"m"}, checker.Unlock{"m"}}, checker.Thread{checker.Lock{"m"}})
	held := replay(t, threads, nil, 0)
	check(t, "Holders", held.Holders, values{"m": 0})
	check(t, "Enabled", checker.Enabled(threads, held), []int{0})
	free := replay(t, threads, nil, 0, 0)
	check(t, "locks that are held", len(free.Holders), 0)
	check(t, "Enabled", checker.Enabled(threads, free), []int{1})
}

func TestUnlockingALockYouDoNotHoldIsAnError(t *testing.T) {
	threads := program(checker.Thread{checker.Unlock{"m"}}, checker.Thread{checker.Lock{"m"}})
	for _, state := range []checker.State{checker.InitialState(threads, nil), replay(t, threads, nil, 1)} {
		if _, err := checker.Step(threads, state, 0); !errors.Is(err, checker.ErrProgram) {
			t.Errorf("Step from %+v: got error %v, want one that wraps ErrProgram", state, err)
		}
	}
}

func TestStepDoesNotChangeTheGivenState(t *testing.T) {
	threads := program(counter, checker.Thread{checker.Lock{"m"}, checker.Unlock{"m"}})
	state := checker.InitialState(threads, values{"x": 5})
	for _, thread := range []int{0, 1, 0, 0, 1} {
		before := state.Key()
		next, err := checker.Step(threads, state, thread)
		if err != nil {
			t.Fatal(err)
		}
		check(t, "the given state", state.Key(), before)
		state = next
	}
}

func TestFinishedThreadsAreNotEnabled(t *testing.T) {
	threads := program(checker.Thread{checker.Critical{}}, checker.Thread{checker.Critical{}, checker.Critical{}})
	check(t, "Enabled", checker.Enabled(threads, replay(t, threads, nil, 0)), []int{1})
	check(t, "enabled threads at the end", len(checker.Enabled(threads, replay(t, threads, nil, 0, 1, 1))), 0)
}

func TestReplayRefusesAThreadThatCannotRun(t *testing.T) {
	lock := checker.Thread{checker.Lock{"m"}}
	for _, schedule := range []checker.Schedule{{0, 1}, {0, 0}} {
		if state, err := checker.Replay(program(lock, lock), nil, schedule); err == nil {
			t.Errorf("Replay(%v) = %+v, want an error", schedule, state)
		}
	}
}

// ---- validate -----------------------------------------------------------------------------

func TestValidateNamesTheBadInstruction(t *testing.T) {
	for _, bad := range []checker.Instr{
		checker.Load{"r", "nope"},
		checker.Store{"nope", one},
		checker.Cas{"ok", "nope", zero, one},
		checker.JumpIf{"r", "<=", zero, 0},
		checker.Jump{3},
		checker.Jump{-1},
		checker.JumpIf{"r", checker.Equal, zero, 3},
	} {
		threads := program(checker.Thread{checker.Critical{}}, checker.Thread{checker.Critical{}, bad})
		err := checker.Validate(threads, values{"x": 0})
		if err == nil || !strings.HasPrefix(err.Error(), "thread 1, instruction 1: ") {
			t.Errorf("Validate with %#v: got error %v, want \"thread 1, instruction 1: ...\"", bad, err)
		}
		if _, err := checker.Explore(threads, values{"x": 0}, nil, 100); err == nil {
			t.Errorf("Explore with %#v: want an error", bad)
		}
	}
}

func TestValidateAcceptsGoodPrograms(t *testing.T) {
	threads := program(counter, casIncrement, naiveLock, checker.Thread{checker.Jump{1}})
	if err := checker.Validate(threads, values{"x": 0, "busy": 0}); err != nil {
		t.Error(err)
	}
}

// ---- explore ------------------------------------------------------------------------------

func TestLostUpdateAndItsFixes(t *testing.T) {
	for name, c := range map[string]struct {
		threads []checker.Thread
		want    []int
	}{
		"count++":           {program(counter, counter), []int{1, 2}},
		"behind a lock":     {program(lockedIncrement, lockedIncrement, lockedIncrement), []int{3}},
		"with a cas loop":   {program(casIncrement, casIncrement, casIncrement), []int{3}},
		"one thread at all": {program(counter), []int{1}},
	} {
		report := explore(t, c.threads, values{"x": 0}, nil)
		check(t, name+": final values", report.FinalValues("x"), c.want)
		check(t, name+": violation", describe(report.Violation), "none")
		check(t, name+": deadlock", describe(report.Deadlock), "none")
	}
}

func TestLocksInOppositeOrdersDeadlock(t *testing.T) {
	threads := program(locksInOrder("a", "b"), locksInOrder("b", "a"))
	report := explore(t, threads, nil, nil)
	if report.Deadlock == nil || len(*report.Deadlock) != 2 {
		t.Fatalf("deadlock = %s, want a schedule of 2 steps", describe(report.Deadlock))
	}
	stuck := replay(t, threads, nil, *report.Deadlock...)
	check(t, "enabled threads", len(checker.Enabled(threads, stuck)), 0)
	check(t, "IsFinal", checker.IsFinal(threads, stuck), false)
	check(t, "violation", describe(report.Violation), "none")
	check(t, "final states", len(report.Finals), 1)
}

func TestLockOrderingRemovesTheDeadlock(t *testing.T) {
	threads := program(locksInOrder("a", "b"), locksInOrder("a", "b"))
	report := explore(t, threads, nil, checker.MutualExclusion(threads))
	check(t, "deadlock", describe(report.Deadlock), "none")
	check(t, "violation", describe(report.Violation), "none")
	check(t, "final states", len(report.Finals), 1)
}

func TestAThreadWaitingForItsOwnLockDeadlocks(t *testing.T) {
	report := explore(t, program(checker.Thread{checker.Lock{"m"}, checker.Lock{"m"}}), nil, nil)
	check(t, "deadlock", describe(report.Deadlock), "[0]")
}

func TestANaiveFlagLockBreaksMutualExclusion(t *testing.T) {
	threads := program(naiveLock, naiveLock)
	invariant := checker.MutualExclusion(threads)
	report := explore(t, threads, values{"busy": 0}, invariant)
	if report.Violation == nil || len(*report.Violation) != 6 {
		t.Fatalf("violation = %s, want a schedule of 6 steps", describe(report.Violation))
	}
	check(t, "the invariant after the schedule", invariant(replay(t, threads, values{"busy": 0}, *report.Violation...)), false)
}

func TestPetersonKeepsMutualExclusionWithoutDeadlock(t *testing.T) {
	threads := program(peterson(0, 1), peterson(1, 0))
	report := explore(t, threads, values{"flag0": 0, "flag1": 0, "turn": 0}, checker.MutualExclusion(threads))
	check(t, "violation", describe(report.Violation), "none")
	check(t, "deadlock", describe(report.Deadlock), "none")
	check(t, "final values of flag0", report.FinalValues("flag0"), []int{0})
}

func TestMutualExclusionCountsThreadsAtACriticalInstruction(t *testing.T) {
	critical := checker.Thread{checker.Critical{}}
	threads := program(critical, critical, checker.Thread{checker.Store{"x", one}})
	invariant := checker.MutualExclusion(threads)
	check(t, "two threads inside", invariant(checker.InitialState(threads, values{"x": 0})), false)
	check(t, "one thread inside", invariant(replay(t, threads, values{"x": 0}, 0)), true)
}

func TestTheReportedScheduleIsAShortestOne(t *testing.T) {
	// thread 0 sets x after 20 steps; thread 1 sets it at once
	set := checker.Thread{checker.Store{"x", one}}
	report := explore(t, program(slices.Concat(additions(20), set), set), values{"x": 0}, func(s checker.State) bool {
		return s.Shared["x"] == 0
	})
	check(t, "violation", describe(report.Violation), "[1]")
}

func TestAProgramErrorIsAViolationWithItsSchedule(t *testing.T) {
	threads := program(
		checker.Thread{checker.Critical{}, checker.Critical{}},
		checker.Thread{checker.Lock{"m"}, checker.Critical{}, checker.Unlock{"n"}},
	)
	check(t, "violation", describe(explore(t, threads, nil, nil).Violation), "[1 1 1]")
	if _, err := checker.Replay(threads, nil, checker.Schedule{1, 1, 1}); !errors.Is(err, checker.ErrProgram) {
		t.Errorf("Replay: got error %v, want one that wraps ErrProgram", err)
	}
}

func TestExplorationGoesOnAfterAViolation(t *testing.T) {
	report := explore(t, program(counter, counter), values{"x": 0}, func(s checker.State) bool { return s.Shared["x"] != 1 })
	if report.Violation == nil || len(*report.Violation) != 3 {
		t.Errorf("violation = %s, want a schedule of 3 steps", describe(report.Violation))
	}
	check(t, "final values", report.FinalValues("x"), []int{1, 2})
}

func TestTheInitialStateCanBreakTheInvariant(t *testing.T) {
	report := explore(t, program(counter), values{"x": 0}, func(checker.State) bool { return false })
	check(t, "violation", describe(report.Violation), "[]")
}

func TestRepeatedStatesAreMerged(t *testing.T) {
	for _, c := range [][3]int{{1, 7, 8}, {2, 5, 36}, {3, 4, 125}, {5, 3, 1024}} {
		report := explore(t, slices.Repeat(program(additions(c[1])), c[0]), nil, nil)
		check(t, fmt.Sprintf("states of %d threads of %d steps", c[0], c[1]), report.States, c[2])
		check(t, "final states", len(report.Finals), 1)
	}
}

func TestADeepProgram(t *testing.T) {
	loop := checker.Thread{
		checker.Load{"i", "n"}, checker.Add{"i", one}, checker.Store{"n", checker.Reg("i")},
		checker.JumpIf{"i", checker.Less, checker.Lit(3000), 0},
	}
	report := explore(t, program(loop), values{"n": 0}, nil)
	check(t, "states", report.States, 12_001)
	check(t, "final values", report.FinalValues("n"), []int{3000})
}

func TestSixteenThousandStatesInAFewSeconds(t *testing.T) {
	started := time.Now()
	check(t, "states", explore(t, slices.Repeat(program(additions(4)), 6), nil, nil).States, 15_625)
	if elapsed := time.Since(started); elapsed > 10*time.Second {
		t.Errorf("too slow: %v", elapsed)
	}
}

func TestTheLimitStopsAStateExplosion(t *testing.T) {
	sixteen := program(additions(3), additions(3))
	for _, c := range []struct {
		threads   []checker.Thread
		maxStates int
	}{{slices.Repeat(program(additions(10)), 8), 5_000}, {sixteen, 15}} {
		if _, err := checker.Explore(c.threads, nil, nil, c.maxStates); !errors.Is(err, checker.ErrTooManyStates) {
			t.Errorf("limit of %d states: got error %v, want one that wraps ErrTooManyStates", c.maxStates, err)
		}
	}
	if report, err := checker.Explore(sixteen, nil, nil, 16); err != nil || report.States != 16 {
		t.Errorf("limit of 16 states: got %d states, error %v; want 16 states", report.States, err)
	}
}
