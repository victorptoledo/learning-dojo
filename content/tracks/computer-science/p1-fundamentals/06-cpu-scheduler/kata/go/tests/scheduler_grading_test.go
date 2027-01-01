package scheduler_test

import (
	"fmt"
	"math/rand"
	"reflect"
	"slices"
	"strings"
	"testing"

	"dojo/scheduler"
)

// jobsOf reads "A 0 8, B 1 4" as job A (arrival 0, burst 8) and job B (arrival 1, burst 4).
func jobsOf(text string) []scheduler.Job {
	var jobs []scheduler.Job
	for part := range strings.SplitSeq(text, ", ") {
		var job scheduler.Job
		if _, err := fmt.Sscan(part, &job.Name, &job.Arrival, &job.Burst); err != nil {
			panic(err)
		}
		jobs = append(jobs, job)
	}
	return jobs
}

// show writes a timeline in the same notation: name, start and end of each slice.
func show(timeline []scheduler.Slice) string {
	var parts []string
	for _, s := range timeline {
		parts = append(parts, fmt.Sprintf("%s %d %d", s.Name, s.Start, s.End))
	}
	return strings.Join(parts, ", ")
}

type policy = func([]scheduler.Job) ([]scheduler.Slice, error)

func roundRobin(quantum, switchCost int) policy {
	return func(jobs []scheduler.Job) ([]scheduler.Slice, error) {
		return scheduler.RoundRobin(jobs, quantum, switchCost)
	}
}

const example = "A 0 8, B 1 4, C 2 9, D 3 5"

func TestTimelines(t *testing.T) {
	for _, c := range []struct {
		name string
		run  policy
		jobs string
		want string
	}{
		{"FCFS of the example", scheduler.FCFS, example, "A 0 8, B 8 12, C 12 21, D 21 26"},
		{"FCFS keeps the input order on ties", scheduler.FCFS, "late 5 1, x 0 2, y 0 2", "x 0 2, y 2 4, late 5 6"},
		{"FCFS idle gap", scheduler.FCFS, "a 2 1, b 9 2", "a 2 3, b 9 11"},
		{"SJF of the example", scheduler.SJF, example, "A 0 8, B 8 12, D 12 17, C 17 26"},
		{"SJF ties", scheduler.SJF, "long 0 10, p 3 2, q 1 2, r 1 2", "long 0 10, q 10 12, r 12 14, p 14 16"},
		{"SJF idle gap", scheduler.SJF, "a 2 1, b 9 2", "a 2 3, b 9 11"},
		{"SRTF of the example", scheduler.SRTF, example, "A 0 1, B 1 5, D 5 10, A 10 17, C 17 26"},
		{"SRTF does not preempt for an equal time", scheduler.SRTF, "a 0 4, b 2 2", "a 0 4, b 4 6"},
		{"SRTF idle gap", scheduler.SRTF, "a 2 1, b 9 2", "a 2 3, b 9 11"},
		{"RoundRobin of the example", roundRobin(3, 0), example,
			"A 0 3, B 3 6, C 6 9, D 9 12, A 12 15, B 15 16, C 16 19, D 19 21, A 21 23, C 23 26"},
		{"RoundRobin queues a new arrival before the preempted job", roundRobin(2, 0), "a 0 4, b 2 2", "a 0 2, b 2 4, a 4 6"},
		{"RoundRobin merges a job that is alone", roundRobin(3, 0), "solo 0 7", "solo 0 7"},
		{"RoundRobin merges a job that stays alone", roundRobin(2, 0), "a 0 2, b 0 6", "a 0 2, b 2 8"},
		{"RoundRobin charges switches", roundRobin(2, 1), "A 0 5, B 0 3", "A 0 2, B 3 5, A 6 8, B 9 10, A 11 12"},
		{"RoundRobin has no switch cost after idle time", roundRobin(5, 2), "a 0 2, b 10 3", "a 0 2, b 10 13"},
		// a 0-2, switch 2-3 (c arrives at 3, after b was chosen), b 3-5, switch, c 6-7
		{"RoundRobin admits arrivals during a switch", roundRobin(2, 1), "a 0 2, b 0 2, c 3 1", "a 0 2, b 3 5, c 6 7"},
		{"RoundRobin idle gap", roundRobin(4, 0), "a 2 1, b 9 2", "a 2 3, b 9 11"},
	} {
		t.Run(c.name, func(t *testing.T) {
			jobs := jobsOf(c.jobs)
			got, err := c.run(jobs)
			if err != nil || show(got) != c.want {
				t.Errorf("got  %s (error %v)\nwant %s", show(got), err, c.want)
			}
			if !slices.Equal(jobs, jobsOf(c.jobs)) {
				t.Errorf("the input changed to %v", jobs)
			}
		})
	}
}

func TestMeasureTheExample(t *testing.T) {
	jobs := jobsOf(example)
	timeline, _ := scheduler.RoundRobin(jobs, 3, 0)
	got, err := scheduler.Measure(jobs, timeline)
	want := scheduler.Metrics{
		Turnaround: map[string]int{"A": 23, "B": 15, "C": 24, "D": 18},
		Waiting:    map[string]int{"A": 15, "B": 11, "C": 15, "D": 13},
		Response:   map[string]int{"A": 0, "B": 2, "C": 4, "D": 6},
	}
	if err != nil || !reflect.DeepEqual(got, want) {
		t.Errorf("Measure() = %v, %v; want %v", got, err, want)
	}
}

func TestMeasureRejectsATimelineThatDoesNotFinishAJob(t *testing.T) {
	if got, err := scheduler.Measure(jobsOf(example), []scheduler.Slice{{"A", 0, 8}}); err == nil {
		t.Errorf("Measure() = %v, want an error", got)
	}
}

func TestInvalidInputIsRejected(t *testing.T) {
	policies := map[string]policy{
		"FCFS": scheduler.FCFS, "SJF": scheduler.SJF, "SRTF": scheduler.SRTF, "RoundRobin": roundRobin(2, 0),
	}
	for name, run := range policies {
		for _, jobs := range [][]scheduler.Job{nil, jobsOf("a 0 0"), jobsOf("a -1 2"), jobsOf("a 0 1, a 1 1")} {
			if got, err := run(jobs); err == nil {
				t.Errorf("%s(%v) = %v, want an error", name, jobs, got)
			}
		}
	}
	for _, c := range [][2]int{{0, 0}, {-1, 0}, {2, -1}} {
		if got, err := scheduler.RoundRobin(jobsOf(example), c[0], c[1]); err == nil {
			t.Errorf("RoundRobin(quantum %d, switch cost %d) = %v, want an error", c[0], c[1], got)
		}
	}
}

func randomJobs(random *rand.Rand) []scheduler.Job {
	jobs := make([]scheduler.Job, 1+random.Intn(9))
	for i := range jobs {
		jobs[i] = scheduler.Job{Name: fmt.Sprint("j", i), Arrival: random.Intn(31), Burst: 1 + random.Intn(12)}
	}
	return jobs
}

// waiting checks that a policy gives a valid timeline, and returns its average waiting time.
func waiting(t *testing.T, name string, run policy, jobs []scheduler.Job) float64 {
	t.Helper()
	timeline, err := run(jobs)
	if err != nil {
		t.Fatalf("%s(%v): %v", name, jobs, err)
	}
	arrival := map[string]int{}
	for _, job := range jobs {
		arrival[job.Name] = job.Arrival
	}
	for i, s := range timeline {
		if s.Start >= s.End || s.Start < arrival[s.Name] {
			t.Fatalf("%s(%v): bad slice %v", name, jobs, s)
		}
		if i == 0 {
			continue
		}
		if before := timeline[i-1]; before.End > s.Start || before.Name == s.Name && before.End == s.Start {
			t.Fatalf("%s(%v): overlapping or unmerged slices %v %v", name, jobs, before, s)
		}
	}
	m, err := scheduler.Measure(jobs, timeline)
	if err != nil {
		t.Fatalf("%s(%v): %v", name, jobs, err)
	}
	return m.AverageWaiting()
}

func TestRandomWorkloads(t *testing.T) {
	random := rand.New(rand.NewSource(5))
	for range 300 {
		jobs := randomJobs(random)
		best := waiting(t, "SRTF", scheduler.SRTF, jobs) - 1e-9
		for name, run := range map[string]policy{
			"FCFS": scheduler.FCFS, "SJF": scheduler.SJF, "RoundRobin": roundRobin(1+random.Intn(6), random.Intn(3)),
		} {
			if got := waiting(t, name, run, jobs); got < best {
				t.Fatalf("SRTF is optimal, but on %v it waits %v and %s %v", jobs, best, name, got)
			}
		}
	}
}

func TestSJFBeatsFCFSWhenEveryoneArrivesTogether(t *testing.T) {
	random := rand.New(rand.NewSource(9))
	for range 200 {
		jobs := randomJobs(random)
		for i := range jobs {
			jobs[i].Arrival = 0
		}
		if sjf, fcfs := waiting(t, "SJF", scheduler.SJF, jobs), waiting(t, "FCFS", scheduler.FCFS, jobs); sjf > fcfs+1e-9 {
			t.Fatalf("on %v SJF waits %v and FCFS %v", jobs, sjf, fcfs)
		}
	}
}
