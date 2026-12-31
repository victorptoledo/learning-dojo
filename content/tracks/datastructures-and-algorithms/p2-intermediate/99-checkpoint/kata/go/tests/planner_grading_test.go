package planner_test

import (
	"fmt"
	"maps"
	"math/rand"
	"slices"
	"testing"
	"time"

	"dojo/planner"
)

const limit = 5 * time.Second

type spec struct {
	duration int
	deps     []string
}

// graph has the tasks by name, and the names in the order in which they are added.
type graph struct {
	specs map[string]spec
	names []string
}

func (g graph) planner(t *testing.T) *planner.Planner {
	t.Helper()
	plan := planner.New()
	for _, name := range g.names {
		add(t, plan, name, g.specs[name].duration, g.specs[name].deps...)
	}
	return plan
}

// randomGraph is acyclic when every task only depends on tasks created before it.
func randomGraph(random *rand.Rand, size int, acyclic bool) graph {
	names := make([]string, size)
	for i, letter := range random.Perm(size) { // the creation order differs from the name order
		names[i] = "t" + string(rune('a'+letter))
	}
	g := graph{specs: map[string]spec{}}
	for i, name := range names {
		var deps []string
		for j, other := range names {
			if other != name && (!acyclic || j < i) && random.Intn(3) == 0 {
				deps = append(deps, other)
			}
		}
		g.specs[name] = spec{random.Intn(10), deps}
	}
	for _, i := range random.Perm(size) { // a dependency may be added later
		g.names = append(g.names, names[i])
	}
	return g
}

// ---- slow references ----

func (g graph) order() []string {
	placed := []string{}
	for len(placed) < len(g.names) {
		var ready []string
		for name, s := range g.specs {
			waits := slices.ContainsFunc(s.deps, func(dep string) bool { return !slices.Contains(placed, dep) })
			if !waits && !slices.Contains(placed, name) {
				ready = append(ready, name)
			}
		}
		if len(ready) == 0 {
			return nil // a cycle
		}
		placed = append(placed, slices.Min(ready))
	}
	return placed
}

func (g graph) finish(name string) int {
	start := 0
	for _, dep := range g.specs[name].deps {
		start = max(start, g.finish(dep))
	}
	return start + g.specs[name].duration
}

func (g graph) criticalPath() []string {
	var path []string
	for candidates := g.names; len(candidates) > 0; candidates = g.specs[path[0]].deps {
		best := candidates[0]
		for _, name := range candidates {
			if a, b := g.finish(name), g.finish(best); a > b || a == b && name < best {
				best = name
			}
		}
		path = slices.Insert(path, 0, best)
	}
	return path
}

func (g graph) affected(task string) []string {
	found := map[string]bool{task: true}
	for range g.names {
		for name, s := range g.specs {
			if slices.ContainsFunc(s.deps, func(dep string) bool { return found[dep] }) {
				found[name] = true
			}
		}
	}
	delete(found, task)
	return slices.Sorted(maps.Keys(found))
}

func equal(t *testing.T, call string, got, want []string, g graph) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Fatalf("%s = %v, want %v for %v", call, got, want, g.specs)
	}
}

// ---- small random graphs ----

func TestAcyclicGraphsMatchTheSlowReferences(t *testing.T) {
	random := rand.New(rand.NewSource(31))
	for range 300 {
		g := randomGraph(random, 1+random.Intn(9), true)
		plan := g.planner(t)
		equal(t, "Order", must(plan.Order()), g.order(), g)
		equal(t, "FindCycle", must(plan.FindCycle()), nil, g)
		total := 0
		for _, name := range g.names {
			total = max(total, g.finish(name))
			check(t, "EarliestFinish of "+name, must(plan.EarliestFinish(name)), g.finish(name))
			equal(t, "AffectedBy of "+name, must(plan.AffectedBy(name)), g.affected(name), g)
		}
		check(t, "TotalTime", must(plan.TotalTime()), total)
		equal(t, "CriticalPath", must(plan.CriticalPath()), g.criticalPath(), g)
	}
}

func TestCyclesAreFoundAndBlockTheOtherAnswers(t *testing.T) {
	random := rand.New(rand.NewSource(32))
	cyclic := 0
	for range 300 {
		g := randomGraph(random, 2+random.Intn(7), false)
		plan := g.planner(t)
		cycle := must(plan.FindCycle())
		if g.order() != nil {
			equal(t, "FindCycle", cycle, nil, g)
			continue
		}
		cyclic++
		if len(cycle) < 3 || cycle[0] != cycle[len(cycle)-1] {
			t.Fatalf("FindCycle = %v, want two tasks or more, the first one again at the end", cycle)
		}
		for i, name := range cycle[1:] {
			if !slices.Contains(g.specs[cycle[i]].deps, name) {
				t.Errorf("%s does not depend on %s in %v", cycle[i], name, cycle)
			}
		}
		_, orderErr := plan.Order()
		_, totalErr := plan.TotalTime()
		_, pathErr := plan.CriticalPath()
		_, finishErr := plan.EarliestFinish(g.names[0])
		if orderErr == nil || totalErr == nil || pathErr == nil || finishErr == nil {
			t.Error("a question about the order must return an error when there is a cycle")
		}
		equal(t, "AffectedBy", must(plan.AffectedBy(g.names[0])), g.affected(g.names[0]), g) // still works
	}
	if cyclic <= 50 {
		t.Error("the generator should produce cycles")
	}
}

func TestBadInputAndUnknownTasks(t *testing.T) {
	plan := planner.New()
	refuse := func(name string, duration int, dependsOn ...string) {
		t.Helper()
		if err := plan.AddTask(name, duration, dependsOn...); err == nil {
			t.Errorf("AddTask(%q, %d, %q) was accepted", name, duration, dependsOn)
		}
	}
	refuse(" ", 1)
	refuse("", 1)
	refuse("a", -1)
	refuse("a", 1, "a")
	check(t, "the order of nothing", len(must(plan.Order())), 0)
	check(t, "the time of nothing", must(plan.TotalTime()), 0)
	check(t, "the path of nothing", len(must(plan.CriticalPath())), 0)
	add(t, plan, "a", 1, "b", "b")
	refuse("a", 1)
	if order, err := plan.Order(); err == nil {
		t.Errorf("Order = %v while b is not known", order)
	}
	if cycle, err := plan.FindCycle(); err == nil {
		t.Errorf("FindCycle = %v while b is not known", cycle)
	}
	add(t, plan, "b", 2)
	check(t, "Order after AddTask", must(plan.Order()), []string{"b", "a"})
	check(t, "EarliestFinish", must(plan.EarliestFinish("a")), 3)
	_, finishErr := plan.EarliestFinish("zzz")
	_, affectedErr := plan.AffectedBy("zzz")
	if finishErr == nil || affectedErr == nil {
		t.Error("an unknown task was accepted")
	}
}

// ---- large builds ----

const size = 200_000

func manyNames() []string {
	names := make([]string, size)
	for i := range names {
		names[i] = fmt.Sprintf("t%06d", i)
	}
	return names
}

func TestALongChainAddedBackwards(t *testing.T) {
	names := manyNames()
	within(t, limit, func() {
		plan := planner.New()
		for i := size - 1; i >= 0; i-- {
			add(t, plan, names[i], 1, names[max(i-1, 0):i]...)
		}
		if !slices.Equal(must(plan.Order()), names) {
			t.Error("the chain is not in order")
		}
		check(t, "the length of a cycle", len(must(plan.FindCycle())), 0)
		check(t, "EarliestFinish of the last", must(plan.EarliestFinish(names[size-1])), size)
		check(t, "TotalTime", must(plan.TotalTime()), size)
		check(t, "the length of the critical path", len(must(plan.CriticalPath())), size)
		check(t, "the tasks after the first", len(must(plan.AffectedBy(names[0]))), size-1)
	})
}

func TestALongCycle(t *testing.T) {
	names := manyNames()
	within(t, limit, func() {
		plan := planner.New()
		for i, name := range names {
			add(t, plan, name, 1, names[(i+1)%size])
		}
		check(t, "the length of the cycle", len(must(plan.FindCycle())), size+1)
		if _, err := plan.Order(); err == nil {
			t.Error("a cycle has no order")
		}
	})
}

func TestALadderNeedsMemoisedFinishTimes(t *testing.T) {
	names := manyNames()
	within(t, limit, func() {
		plan := planner.New()
		want := 0
		for i, name := range names {
			add(t, plan, name, i%3, names[max(i-2, 0):i]...)
			want += i % 3
		}
		check(t, "EarliestFinish of the last", must(plan.EarliestFinish(names[size-1])), want)
		check(t, "TotalTime", must(plan.TotalTime()), want)
	})
}

func TestAWideBuildIsOrderedQuickly(t *testing.T) {
	names, random := manyNames(), rand.New(rand.NewSource(33))
	parents := make([]int, size)
	for i := 1; i < size; i++ {
		parents[i] = random.Intn(i)
	}
	within(t, limit, func() {
		plan := planner.New()
		add(t, plan, names[0], 5)
		for i := 1; i < size; i++ {
			add(t, plan, names[i], 5, names[parents[i]])
		}
		position := map[string]int{}
		for at, name := range must(plan.Order()) {
			position[name] = at
		}
		check(t, "the number of tasks in order", len(position), size)
		for i := 1; i < size; i++ {
			if position[names[parents[i]]] >= position[names[i]] {
				t.Fatalf("%s came before %s", names[i], names[parents[i]])
			}
		}
		check(t, "the tasks after the first", len(must(plan.AffectedBy(names[0]))), size-1)
	})
}
