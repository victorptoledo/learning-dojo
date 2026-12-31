package greedybits_test

import (
	"fmt"
	"reflect"
	"testing"

	"dojo/greedybits"
)

type intervals = []greedybits.Interval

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

func TestIntervals(t *testing.T) {
	check(t, "MaxNonOverlapping", must(greedybits.MaxNonOverlapping(intervals{{1, 3}, {2, 4}, {3, 5}})), 2)
	check(t, "MinRooms", must(greedybits.MinRooms(intervals{{0, 30}, {5, 10}, {15, 20}})), 2)
	check(t, "MinArrows", must(greedybits.MinArrows(intervals{{10, 16}, {2, 8}, {1, 6}, {7, 12}})), 2)
}

func TestDigits(t *testing.T) {
	check(t, "RemoveKDigits 1432219 3", must(greedybits.RemoveKDigits("1432219", 3)), "1219")
	check(t, "RemoveKDigits 10200 1", must(greedybits.RemoveKDigits("10200", 1)), "200")
	check(t, "RemoveKDigits 10 2", must(greedybits.RemoveKDigits("10", 2)), "0")
}

func TestBits(t *testing.T) {
	check(t, "SingleNumber", greedybits.SingleNumber([]int{4, 1, 2, 1, 2}), 4)
	check(t, "NextSameBitCount 6", must(greedybits.NextSameBitCount(6)), 9)
	check(t, "MinAssignmentCost", must(greedybits.MinAssignmentCost([][]int{{9, 2, 7}, {6, 4, 3}, {5, 8, 1}})), 9)
}
