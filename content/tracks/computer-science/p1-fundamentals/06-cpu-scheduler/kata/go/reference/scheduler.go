// Package scheduler simulates CPU scheduling policies on one core, and measures them.
package scheduler

import (
	"cmp"
	"errors"
	"fmt"
	"math"
	"slices"
)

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
	return runToCompletion(jobs, byArrival)
}

// SJF is non-preemptive shortest job first; ties by arrival, then input order.
func SJF(jobs []Job) ([]Slice, error) {
	return runToCompletion(jobs, func(a, b Job) int {
		return cmp.Or(cmp.Compare(a.Burst, b.Burst), byArrival(a, b))
	})
}

// SRTF is preemptive shortest remaining time first; ties by arrival, then input order.
func SRTF(jobs []Job) ([]Slice, error) {
	if err := check(jobs); err != nil {
		return nil, err
	}
	// in this copy, Burst is the time that is left
	pending := slices.Clone(jobs)
	var timeline []Slice
	for t := 0; len(pending) > 0; {
		best, nextArrival := -1, math.MaxInt
		for i, job := range pending {
			if job.Arrival > t {
				nextArrival = min(nextArrival, job.Arrival)
			} else if best < 0 || cmp.Or(cmp.Compare(job.Burst, pending[best].Burst), byArrival(job, pending[best])) < 0 {
				best = i
			}
		}
		if best < 0 {
			t = nextArrival
			continue
		}
		// run until it finishes or until somebody arrives: nothing can change before
		job := &pending[best]
		until := min(t+job.Burst, nextArrival)
		timeline = add(timeline, job.Name, t, until) // your append-and-merge helper
		job.Burst -= until - t
		if job.Burst == 0 {
			pending = slices.Delete(pending, best, best+1)
		}
		t = until
	}
	return timeline, nil
}

// RoundRobin runs each job for at most quantum, and pays switchCost between different jobs.
func RoundRobin(jobs []Job, quantum, switchCost int) ([]Slice, error) {
	if err := check(jobs); err != nil {
		return nil, err
	}
	if quantum <= 0 || switchCost < 0 {
		return nil, errors.New("the quantum must be positive and the switch cost not negative")
	}
	arriving := slices.Clone(jobs)
	slices.SortStableFunc(arriving, byArrival)
	var queue []Job // Burst is the time that is left
	var timeline []Slice
	t, last := 0, ""
	admit := func() {
		for len(arriving) > 0 && arriving[0].Arrival <= t {
			queue = append(queue, arriving[0])
			arriving = arriving[1:]
		}
	}
	for admit(); len(queue) > 0 || len(arriving) > 0; {
		if len(queue) == 0 {
			t, last = arriving[0].Arrival, "" // the CPU was idle
			admit()
		}
		job := queue[0]
		queue = queue[1:]
		if last != "" && last != job.Name {
			t += switchCost
			admit()
		}
		run := min(quantum, job.Burst)
		timeline = add(timeline, job.Name, t, t+run)
		t += run
		job.Burst -= run
		admit()
		if job.Burst > 0 {
			queue = append(queue, job)
		}
		last = job.Name
	}
	return timeline, nil
}

// Measure returns the turnaround, waiting and response time of every job in a timeline.
func Measure(jobs []Job, timeline []Slice) (Metrics, error) {
	m := Metrics{map[string]int{}, map[string]int{}, map[string]int{}}
	for _, job := range jobs {
		ran, first, last := 0, math.MaxInt, 0
		for _, slice := range timeline {
			if slice.Name == job.Name {
				ran += slice.End - slice.Start
				first, last = min(first, slice.Start), max(last, slice.End)
			}
		}
		if ran != job.Burst {
			return Metrics{}, fmt.Errorf("the timeline runs %s for %d, not for its burst of %d", job.Name, ran, job.Burst)
		}
		m.Turnaround[job.Name] = last - job.Arrival
		m.Waiting[job.Name] = last - job.Arrival - job.Burst
		m.Response[job.Name] = first - job.Arrival
	}
	return m, nil
}

func byArrival(a, b Job) int {
	return cmp.Compare(a.Arrival, b.Arrival)
}

// runToCompletion gives the free CPU to the first ready job in the given order.
func runToCompletion(jobs []Job, order func(a, b Job) int) ([]Slice, error) {
	if err := check(jobs); err != nil {
		return nil, err
	}
	pending := slices.Clone(jobs)
	slices.SortStableFunc(pending, order)
	var timeline []Slice
	for t := 0; len(pending) > 0; {
		t = max(t, slices.MinFunc(pending, byArrival).Arrival)
		i := slices.IndexFunc(pending, func(job Job) bool { return job.Arrival <= t })
		job := pending[i]
		pending = slices.Delete(pending, i, i+1)
		timeline = add(timeline, job.Name, t, t+job.Burst)
		t += job.Burst
	}
	return timeline, nil
}

// add appends a slice, merging it with the previous one when the same job just continues.
func add(timeline []Slice, name string, start, end int) []Slice {
	if n := len(timeline); n > 0 && timeline[n-1].Name == name && timeline[n-1].End == start {
		timeline[n-1].End = end
		return timeline
	}
	return append(timeline, Slice{name, start, end})
}

func check(jobs []Job) error {
	if len(jobs) == 0 {
		return errors.New("no jobs")
	}
	seen := map[string]bool{}
	for _, job := range jobs {
		if seen[job.Name] || job.Arrival < 0 || job.Burst <= 0 {
			return fmt.Errorf("repeated name or invalid times: %+v", job)
		}
		seen[job.Name] = true
	}
	return nil
}
