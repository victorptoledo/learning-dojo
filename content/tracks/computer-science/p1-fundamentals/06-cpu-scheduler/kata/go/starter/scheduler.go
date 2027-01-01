// Package scheduler simulates CPU scheduling policies on one core, and measures them.
package scheduler

// A Job arrives at some time and needs the CPU for Burst time units.
type Job struct {
	Name           string
	Arrival, Burst int
}

// A Slice is a stretch of time during which one job ran.
type Slice struct {
	Name       string
	Start, End int
}

// Metrics says what every job experienced, by job name.
type Metrics struct {
	Turnaround, Waiting, Response map[string]int
}

func (m Metrics) AverageTurnaround() float64 { return average(m.Turnaround) }
func (m Metrics) AverageWaiting() float64    { return average(m.Waiting) }
func (m Metrics) AverageResponse() float64   { return average(m.Response) }

func average(times map[string]int) float64 {
	sum := 0
	for _, time := range times {
		sum += time
	}
	return float64(sum) / float64(len(times))
}

// FCFS is first come, first served: arrival order, each job to completion.
func FCFS(jobs []Job) ([]Slice, error) {
	panic("todo write FCFS()")
}

// SJF is non-preemptive shortest job first; ties by arrival, then input order.
func SJF(jobs []Job) ([]Slice, error) {
	panic("todo write SJF()")
}

// SRTF is preemptive shortest remaining time first; ties by arrival, then input order.
func SRTF(jobs []Job) ([]Slice, error) {
	panic("todo write SRTF()")
}

// RoundRobin runs each job for at most quantum, and pays switchCost between different jobs.
func RoundRobin(jobs []Job, quantum, switchCost int) ([]Slice, error) {
	panic("todo write RoundRobin()")
}

// Measure returns the turnaround, waiting and response time of every job in a timeline.
func Measure(jobs []Job, timeline []Slice) (Metrics, error) {
	panic("todo write Measure()")
}
