package greedybits

import (
	"cmp"
	"errors"
	"fmt"
	"math"
	"math/bits"
	"slices"
	"strings"
)

// Interval is half-open, [Start, End), for meetings, and closed, [Start, End], for balloons.
type Interval struct{ Start, End int }

// MaxNonOverlapping is the most half-open intervals that do not overlap.
func MaxNonOverlapping(intervals []Interval) (int, error) {
	if err := checkHalfOpen(intervals); err != nil {
		return 0, err
	}
	count, lastEnd := 0, math.MinInt
	for _, i := range sortedByEnd(intervals) {
		if i.Start >= lastEnd {
			count++
			lastEnd = i.End
		}
	}
	return count, nil
}

// MinRooms is the fewest rooms that hold every half-open meeting.
func MinRooms(meetings []Interval) (int, error) {
	if err := checkHalfOpen(meetings); err != nil {
		return 0, err
	}
	var starts, ends []int
	for _, m := range meetings {
		starts, ends = append(starts, m.Start), append(ends, m.End)
	}
	slices.Sort(starts)
	slices.Sort(ends)
	rooms, ended := 0, 0
	for _, start := range starts {
		if ends[ended] <= start {
			ended++
		} else {
			rooms++ // a new one opens only when no meeting has ended
		}
	}
	return rooms, nil
}

// MinArrows is the fewest arrows that burst every closed balloon.
func MinArrows(balloons []Interval) (int, error) {
	arrows, arrow := 0, 0
	for _, b := range sortedByEnd(balloons) {
		if b.Start > b.End {
			return 0, fmt.Errorf("bad balloon %v", b)
		}
		if arrows == 0 || b.Start > arrow {
			arrows++
			arrow = b.End
		}
	}
	return arrows, nil
}

// RemoveKDigits is the smallest number left after removing exactly k digits.
func RemoveKDigits(number string, k int) (string, error) {
	if k < 0 || k > len(number) {
		return "", fmt.Errorf("cannot remove %d of %d digits", k, len(number))
	}
	keep := len(number) - k
	var kept []byte
	for _, digit := range []byte(number) {
		if digit < '0' || digit > '9' {
			return "", errors.New("not a number")
		}
		for k > 0 && len(kept) > 0 && kept[len(kept)-1] > digit {
			kept = kept[:len(kept)-1]
			k--
		}
		kept = append(kept, digit)
	}
	smallest := strings.TrimLeft(string(kept[:keep]), "0")
	return cmp.Or(smallest, "0"), nil
}

// SingleNumber is the value that appears once when every other appears twice.
func SingleNumber(values []int) int {
	result := 0
	for _, value := range values {
		result ^= value
	}
	return result
}

// NextSameBitCount is the smallest int above x with the same number of 1 bits.
func NextSameBitCount(x int) (int, error) {
	if x <= 0 {
		return 0, fmt.Errorf("%d is not positive", x)
	}
	lowest := x & -x     // the lowest 1 bit
	ripple := x + lowest // carries the lowest block of 1s into the first 0 above it
	if ripple < 0 {
		return 0, fmt.Errorf("no larger int has as many 1 bits as %d", x)
	}
	ones := ((x ^ ripple) >> 2) / lowest // the 1s that must move back to the bottom
	return ripple | ones, nil
}

// MinAssignmentCost is the cheapest way to give n workers one of n jobs each, n at most 16.
func MinAssignmentCost(cost [][]int) (int, error) {
	n := len(cost)
	if n > 16 {
		return 0, fmt.Errorf("%d workers are more than 16", n)
	}
	for _, row := range cost {
		if len(row) != n {
			return 0, errors.New("the matrix is not square")
		}
	}
	best := make([]int, 1<<n) // per set of jobs that are taken
	for mask := 1; mask < len(best); mask++ {
		row := cost[bits.OnesCount(uint(mask))-1] // the last worker who took a job
		best[mask] = math.MaxInt
		for job := range n {
			if mask&(1<<job) != 0 {
				best[mask] = min(best[mask], best[mask&^(1<<job)]+row[job])
			}
		}
	}
	return best[len(best)-1], nil
}

func checkHalfOpen(intervals []Interval) error {
	for _, i := range intervals {
		if i.Start >= i.End {
			return fmt.Errorf("bad interval %v", i)
		}
	}
	return nil
}

func sortedByEnd(intervals []Interval) []Interval {
	return slices.SortedFunc(slices.Values(intervals), func(a, b Interval) int {
		return cmp.Compare(a.End, b.End)
	})
}
