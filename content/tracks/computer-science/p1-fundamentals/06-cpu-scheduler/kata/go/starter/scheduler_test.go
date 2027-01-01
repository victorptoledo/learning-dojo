package scheduler_test

import (
	"maps"
	"slices"
	"testing"

	"dojo/scheduler"
)

var fourJobs = []scheduler.Job{{"A", 0, 8}, {"B", 1, 4}, {"C", 2, 9}, {"D", 3, 5}}

func TestFCFSRunsJobsInArrivalOrder(t *testing.T) {
	got, err := scheduler.FCFS(fourJobs)
	want := []scheduler.Slice{{"A", 0, 8}, {"B", 8, 12}, {"C", 12, 21}, {"D", 21, 26}}
	if err != nil || !slices.Equal(got, want) {
		t.Errorf("FCFS() = %v, %v; want %v", got, err, want)
	}
}

func TestFCFSMetrics(t *testing.T) {
	timeline, _ := scheduler.FCFS(fourJobs)
	got, err := scheduler.Measure(fourJobs, timeline)
	if err != nil {
		t.Fatal(err)
	}
	if want := map[string]int{"A": 8, "B": 11, "C": 19, "D": 23}; !maps.Equal(got.Turnaround, want) {
		t.Errorf("turnaround %v, want %v", got.Turnaround, want)
	}
	if got.AverageWaiting() != 8.75 {
		t.Errorf("average waiting %v, want 8.75", got.AverageWaiting())
	}
}
