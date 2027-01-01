package planner

// Planner orders build tasks, finds cycles, and computes finish times and the critical path.
type Planner struct{}

// New returns a planner without tasks.
func New() *Planner {
	panic("todo new")
}

// AddTask adds a task; its dependencies may be added later.
func (p *Planner) AddTask(name string, duration int, dependsOn ...string) error {
	panic("todo add task")
}

// Order returns every task after its dependencies, the alphabetically smallest ready one first.
func (p *Planner) Order() ([]string, error) {
	panic("todo order")
}

// FindCycle returns one cycle, which starts and ends with the same task, or nil.
func (p *Planner) FindCycle() ([]string, error) {
	panic("todo find cycle")
}

// EarliestFinish is when the task ends if everything independent runs in parallel.
func (p *Planner) EarliestFinish(task string) (int, error) {
	panic("todo earliest finish")
}

// TotalTime is the latest finish of any task.
func (p *Planner) TotalTime() (int, error) {
	panic("todo total time")
}

// CriticalPath returns the chain of tasks that sets the total time, first task first.
func (p *Planner) CriticalPath() ([]string, error) {
	panic("todo critical path")
}

// AffectedBy returns every task that depends on this one, directly or not, sorted by name.
func (p *Planner) AffectedBy(task string) ([]string, error) {
	panic("todo affected by")
}
