package planner_test

import (
	"fmt"
	"reflect"
	"testing"

	"dojo/planner"
)

// must turns (answer, error) into the answer, and panics on an error.
func must[T any](answer T, err error) T {
	if err != nil {
		panic(fmt.Sprintf("unexpected error: %v", err))
	}
	return answer
}

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func add(t *testing.T, plan *planner.Planner, name string, duration int, dependsOn ...string) {
	t.Helper()
	if err := plan.AddTask(name, duration, dependsOn...); err != nil {
		t.Fatalf("AddTask(%q) failed: %v", name, err)
	}
}

func TestTheExampleOfTheReadme(t *testing.T) {
	plan := planner.New()
	add(t, plan, "compile", 30)
	add(t, plan, "test", 60, "compile")
	add(t, plan, "docs", 20, "compile")
	add(t, plan, "package", 10, "test", "docs")
	check(t, "Order", must(plan.Order()), []string{"compile", "docs", "test", "package"})
	check(t, "EarliestFinish", must(plan.EarliestFinish("test")), 90)
	check(t, "TotalTime", must(plan.TotalTime()), 100)
	check(t, "CriticalPath", must(plan.CriticalPath()), []string{"compile", "test", "package"})
	check(t, "AffectedBy", must(plan.AffectedBy("compile")), []string{"docs", "package", "test"})
	if cycle := must(plan.FindCycle()); cycle != nil {
		t.Errorf("FindCycle = %v, want nil", cycle)
	}
}
