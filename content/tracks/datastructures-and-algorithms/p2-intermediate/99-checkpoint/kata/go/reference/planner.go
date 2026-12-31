package planner

import (
	"cmp"
	"container/heap"
	"errors"
	"fmt"
	"maps"
	"slices"
	"sort"
	"strings"
)

type task struct {
	duration  int
	dependsOn []string
}

// analysis is everything derived from the tasks, computed once until the next AddTask.
type analysis struct {
	dependents map[string][]string
	order      []string
	finish     map[string]int
}

// Planner orders build tasks, finds cycles, and computes finish times and the critical path.
type Planner struct {
	tasks  map[string]task
	cached *analysis
}

// New returns a planner without tasks.
func New() *Planner {
	return &Planner{tasks: map[string]task{}}
}

// AddTask adds a task; its dependencies may be added later.
func (p *Planner) AddTask(name string, duration int, dependsOn ...string) error {
	_, duplicate := p.tasks[name]
	switch {
	case strings.TrimSpace(name) == "":
		return errors.New("a task needs a name")
	case duplicate:
		return fmt.Errorf("duplicate task %q", name)
	case duration < 0:
		return fmt.Errorf("negative duration for %q", name)
	case slices.Contains(dependsOn, name):
		return fmt.Errorf("%q depends on itself", name)
	}
	unique := slices.Compact(slices.Sorted(slices.Values(dependsOn)))
	p.tasks[name] = task{duration, unique}
	p.cached = nil
	return nil
}

// Order returns every task after its dependencies, the alphabetically smallest ready one first.
func (p *Planner) Order() ([]string, error) {
	a, err := p.acyclic()
	if err != nil {
		return nil, err
	}
	return slices.Clone(a.order), nil
}

// FindCycle returns one cycle, which starts and ends with the same task, or nil.
func (p *Planner) FindCycle() ([]string, error) {
	if _, err := p.analyse(); err != nil { // an unknown dependency
		return nil, err
	}
	type step struct {
		name string
		left []string // the dependencies that are still to try
	}
	done := map[string]bool{}
	for start := range p.tasks {
		if done[start] {
			continue
		}
		path := []step{{start, p.tasks[start].dependsOn}}
		position := map[string]int{start: 0}
		for len(path) > 0 {
			top := &path[len(path)-1]
			if len(top.left) == 0 {
				done[top.name] = true
				delete(position, top.name)
				path = path[:len(path)-1]
				continue
			}
			next := top.left[0]
			top.left = top.left[1:]
			if at, onPath := position[next]; onPath {
				var cycle []string
				for _, s := range path[at:] {
					cycle = append(cycle, s.name)
				}
				return append(cycle, next), nil
			}
			if !done[next] {
				position[next] = len(path)
				path = append(path, step{next, p.tasks[next].dependsOn})
			}
		}
	}
	return nil, nil
}

// EarliestFinish is when the task ends if everything independent runs in parallel.
func (p *Planner) EarliestFinish(task string) (int, error) {
	if err := p.require(task); err != nil {
		return 0, err
	}
	a, err := p.acyclic()
	if err != nil {
		return 0, err
	}
	return a.finish[task], nil
}

// TotalTime is the latest finish of any task.
func (p *Planner) TotalTime() (int, error) {
	a, err := p.acyclic()
	if err != nil {
		return 0, err
	}
	latest := 0
	for _, finish := range a.finish {
		latest = max(latest, finish)
	}
	return latest, nil
}

// CriticalPath returns the chain of tasks that sets the total time, first task first.
func (p *Planner) CriticalPath() ([]string, error) {
	a, err := p.acyclic()
	if err != nil {
		return nil, err
	}
	latestFirst := func(x, y string) int {
		return cmp.Or(cmp.Compare(a.finish[y], a.finish[x]), cmp.Compare(x, y))
	}
	var path []string
	candidates := a.order
	for len(candidates) > 0 {
		current := slices.MinFunc(candidates, latestFirst)
		path = append(path, current)
		candidates = p.tasks[current].dependsOn
	}
	slices.Reverse(path)
	return path, nil
}

// AffectedBy returns every task that depends on this one, directly or not, sorted by name.
func (p *Planner) AffectedBy(task string) ([]string, error) {
	if err := p.require(task); err != nil {
		return nil, err
	}
	a, err := p.analyse()
	if err != nil {
		return nil, err
	}
	seen := map[string]bool{task: true}
	queue := []string{task}
	for len(queue) > 0 {
		for _, dependent := range a.dependents[queue[0]] {
			if !seen[dependent] {
				seen[dependent] = true
				queue = append(queue, dependent)
			}
		}
		queue = queue[1:]
	}
	delete(seen, task)
	return slices.Sorted(maps.Keys(seen)), nil
}

func (p *Planner) require(name string) error {
	if _, known := p.tasks[name]; !known {
		return fmt.Errorf("unknown task %q", name)
	}
	return nil
}

func (p *Planner) acyclic() (*analysis, error) {
	a, err := p.analyse()
	if err != nil {
		return nil, err
	}
	if len(a.order) < len(p.tasks) {
		return nil, errors.New("the tasks have a cycle")
	}
	return a, nil
}

func (p *Planner) analyse() (*analysis, error) {
	if p.cached != nil {
		return p.cached, nil
	}
	a := &analysis{dependents: map[string][]string{}, finish: map[string]int{}}
	waiting := map[string]int{}
	ready := &nameHeap{}
	for name, t := range p.tasks {
		for _, dependency := range t.dependsOn {
			if _, known := p.tasks[dependency]; !known {
				return nil, fmt.Errorf("%q depends on the unknown task %q", name, dependency)
			}
			a.dependents[dependency] = append(a.dependents[dependency], name)
		}
		waiting[name] = len(t.dependsOn)
		if len(t.dependsOn) == 0 {
			heap.Push(ready, name)
		}
	}
	for ready.Len() > 0 {
		name := heap.Pop(ready).(string)
		start := 0
		for _, dependency := range p.tasks[name].dependsOn {
			start = max(start, a.finish[dependency])
		}
		a.finish[name] = start + p.tasks[name].duration
		a.order = append(a.order, name)
		for _, dependent := range a.dependents[name] {
			waiting[dependent]--
			if waiting[dependent] == 0 {
				heap.Push(ready, dependent)
			}
		}
	}
	p.cached = a
	return a, nil
}

// nameHeap is a heap.Interface with the smallest name first.
type nameHeap struct{ sort.StringSlice }

func (h *nameHeap) Push(name any) { h.StringSlice = append(h.StringSlice, name.(string)) }

func (h *nameHeap) Pop() any {
	last := len(h.StringSlice) - 1
	name := h.StringSlice[last]
	h.StringSlice = h.StringSlice[:last]
	return name
}
