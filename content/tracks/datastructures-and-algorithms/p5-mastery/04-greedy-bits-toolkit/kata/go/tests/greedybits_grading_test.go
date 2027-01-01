package greedybits_test

import (
	"fmt"
	"math"
	"math/bits"
	"math/rand"
	"slices"
	"strconv"
	"strings"
	"testing"
	"time"

	"dojo/greedybits"
)

const limit = 6 * time.Second

func randomIntervals(random *rand.Rand, count, span, shortest int) intervals {
	all := make(intervals, count)
	for i := range all {
		start := random.Intn(2*span) - span
		all[i] = greedybits.Interval{Start: start, End: start + shortest + random.Intn(span/2)}
	}
	return all
}

// subsets returns every subset.
func subsets[T any](items []T) [][]T {
	var all [][]T
	for mask := range 1 << len(items) {
		var chosen []T
		for i, item := range items {
			if mask>>i&1 == 1 {
				chosen = append(chosen, item)
			}
		}
		all = append(all, chosen)
	}
	return all
}

func TestMaxNonOverlappingMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(11))
	for range 300 {
		all := randomIntervals(random, random.Intn(9), 10, 1)
		want := 0
		for _, chosen := range subsets(all) {
			disjoint := true
			for i, a := range chosen {
				for _, b := range chosen[:i] {
					disjoint = disjoint && (a.End <= b.Start || b.End <= a.Start)
				}
			}
			if disjoint {
				want = max(want, len(chosen))
			}
		}
		check(t, fmt.Sprintf("MaxNonOverlapping %v", all), must(greedybits.MaxNonOverlapping(all)), want)
	}
	check(t, "MaxNonOverlapping of nothing", must(greedybits.MaxNonOverlapping(nil)), 0)
	check(t, "MaxNonOverlapping of neighbours", must(greedybits.MaxNonOverlapping(intervals{{1, 2}, {2, 3}, {3, 4}})), 3)
	check(t, "MaxNonOverlapping of large ones", must(greedybits.MaxNonOverlapping(intervals{{math.MinInt, 0}, {0, math.MaxInt}})), 2)
}

func TestMinRoomsMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(12))
	for range 1_000 {
		meetings := randomIntervals(random, random.Intn(12), 15, 1)
		want := 0
		for _, m := range meetings {
			busy := 0
			for _, other := range meetings {
				if other.Start <= m.Start && m.Start < other.End {
					busy++
				}
			}
			want = max(want, busy)
		}
		check(t, fmt.Sprintf("MinRooms %v", meetings), must(greedybits.MinRooms(meetings)), want)
	}
	check(t, "MinRooms of nothing", must(greedybits.MinRooms(nil)), 0)
	check(t, "MinRooms one after the other", must(greedybits.MinRooms(intervals{{9, 10}, {10, 11}, {8, 9}})), 1)
	check(t, "MinRooms of large ones", must(greedybits.MinRooms(intervals{{math.MinInt, 0}, {0, math.MaxInt}})), 1)
}

func TestMinArrowsMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(13))
	for range 300 {
		balloons := randomIntervals(random, random.Intn(9), 10, 0)
		var ends []int // an arrow can always move right to the end of a balloon
		for _, b := range balloons {
			ends = append(ends, b.End)
		}
		want := len(ends)
		for _, arrows := range subsets(ends) {
			all := true
			for _, b := range balloons {
				all = all && slices.ContainsFunc(arrows, func(x int) bool { return b.Start <= x && x <= b.End })
			}
			if all {
				want = min(want, len(arrows))
			}
		}
		check(t, fmt.Sprintf("MinArrows %v", balloons), must(greedybits.MinArrows(balloons)), want)
	}
	check(t, "MinArrows of touching ones", must(greedybits.MinArrows(intervals{{1, 2}, {2, 3}})), 1)
	check(t, "MinArrows of a point", must(greedybits.MinArrows(intervals{{4, 4}})), 1)
	check(t, "MinArrows of large ones", must(greedybits.MinArrows(intervals{{math.MinInt, math.MinInt}, {math.MaxInt, math.MaxInt}})), 2)
}

func TestRemoveKDigitsMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(14))
	for round := range 600 {
		number := ""
		for range 1 + random.Intn(9) {
			number += strconv.Itoa(random.Intn(3 + round%2*7))
		}
		k := random.Intn(len(number) + 1)
		want := math.MaxInt
		for _, kept := range subsets([]byte(number)) {
			if len(kept) == len(number)-k {
				value, _ := strconv.Atoi("0" + string(kept))
				want = min(want, value)
			}
		}
		check(t, fmt.Sprintf("RemoveKDigits %s %d", number, k), must(greedybits.RemoveKDigits(number, k)), strconv.Itoa(want))
	}
	check(t, "RemoveKDigits of nothing", must(greedybits.RemoveKDigits("", 0)), "0")
	check(t, "RemoveKDigits 12345 0", must(greedybits.RemoveKDigits("12345", 0)), "12345")
	check(t, "RemoveKDigits 100 1", must(greedybits.RemoveKDigits("100", 1)), "0")
}

func TestSingleNumber(t *testing.T) {
	random := rand.New(rand.NewSource(15))
	for range 300 {
		single := random.Int() - random.Int()
		values := []int{single}
		for range random.Intn(30) {
			v := random.Intn(1_000) - 500
			values = append(values, v, v)
		}
		random.Shuffle(len(values), func(i, j int) { values[i], values[j] = values[j], values[i] })
		check(t, fmt.Sprintf("SingleNumber %v", values), greedybits.SingleNumber(values), single)
	}
}

func TestNextSameBitCount(t *testing.T) {
	for x := 1; x < 5_000; x++ {
		want := x + 1
		for bits.OnesCount(uint(want)) != bits.OnesCount(uint(x)) {
			want++
		}
		check(t, fmt.Sprintf("NextSameBitCount %d", x), must(greedybits.NextSameBitCount(x)), want)
	}
	check(t, "NextSameBitCount 2^62 - 1", must(greedybits.NextSameBitCount(1<<62-1)), 1<<62+1<<61-1)
	check(t, "NextSameBitCount 2^61", must(greedybits.NextSameBitCount(1<<61)), 1<<62)
	for _, x := range []int{math.MaxInt, math.MaxInt - 1, 1 << 62, 0, -8} {
		if _, err := greedybits.NextSameBitCount(x); err == nil {
			t.Errorf("NextSameBitCount(%d) has no answer, but there was no error", x)
		}
	}
}

func bruteAssignment(cost [][]int, taken int) int {
	if len(cost) == 0 {
		return 0
	}
	best := math.MaxInt
	for job, price := range cost[0] {
		if taken>>job&1 == 0 {
			best = min(best, price+bruteAssignment(cost[1:], taken|1<<job))
		}
	}
	return best
}

func matrix(n int, value func(worker, job int) int) [][]int {
	rows := make([][]int, n)
	for worker := range rows {
		for job := range n {
			rows[worker] = append(rows[worker], value(worker, job))
		}
	}
	return rows
}

func TestMinAssignmentCostMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(16))
	for round := range 150 {
		cost := matrix(random.Intn(7), func(int, int) int { return random.Intn(10 + round%2*999_991) })
		check(t, fmt.Sprintf("MinAssignmentCost %v", cost), must(greedybits.MinAssignmentCost(cost)), bruteAssignment(cost, 0))
	}
}

func TestBadArgumentsAreErrors(t *testing.T) {
	refused := func(call string, err error) {
		t.Helper()
		if err == nil {
			t.Errorf("%s was accepted", call)
		}
	}
	_, err := greedybits.MaxNonOverlapping(intervals{{3, 3}})
	refused("an empty interval", err)
	_, err = greedybits.MinRooms(intervals{{5, 1}})
	refused("a meeting that ends before it starts", err)
	_, err = greedybits.MinRooms(intervals{{1, 2}, {2, 2}})
	refused("an empty meeting", err)
	_, err = greedybits.MinArrows(intervals{{2, 1}})
	refused("a balloon the wrong way round", err)
	for _, bad := range []struct {
		number string
		k      int
	}{{"12a", 1}, {"1٣", 1}, {"-12", 1}, {"12", 3}, {"12", -1}} {
		_, err = greedybits.RemoveKDigits(bad.number, bad.k)
		refused(fmt.Sprintf("RemoveKDigits of %v", bad), err)
	}
	_, err = greedybits.MinAssignmentCost([][]int{{1, 2}})
	refused("a matrix of 1 by 2", err)
	_, err = greedybits.MinAssignmentCost([][]int{{1, 2}, {1}})
	refused("a ragged matrix", err)
	_, err = greedybits.MinAssignmentCost(matrix(17, func(int, int) int { return 0 }))
	refused("a matrix of 17 by 17", err)
}

func TestArgumentsAreNotChanged(t *testing.T) {
	all := intervals{{5, 9}, {1, 3}, {2, 6}}
	must(greedybits.MaxNonOverlapping(all))
	must(greedybits.MinRooms(all))
	must(greedybits.MinArrows(all))
	check(t, "the intervals", all, intervals{{5, 9}, {1, 3}, {2, 6}})
}

// ---- scale ----

func TestLargeIntervalsAndDigits(t *testing.T) {
	random := rand.New(rand.NewSource(17))
	all := randomIntervals(random, 400_000, 1_000_000_000, 1)
	closed := slices.Clone(all)
	for i := range closed {
		closed[i].End--
	}
	number := make([]byte, 400_000)
	for i := range number {
		number[i] = byte('0' + random.Intn(10))
	}
	nines, ones := strings.Repeat("9", 200_000), strings.Repeat("1", 200_000)
	within(t, limit, func() {
		check(t, "MaxNonOverlapping", must(greedybits.MaxNonOverlapping(all)), must(greedybits.MinArrows(closed)))
		if rooms := must(greedybits.MinRooms(all)); rooms <= 40_000 {
			t.Errorf("MinRooms = %d, want more than 40000", rooms)
		}
		if rest := must(greedybits.RemoveKDigits(string(number), 200_000)); len(rest) > 200_000 {
			t.Errorf("RemoveKDigits left %d digits, want at most 200000", len(rest))
		}
		if must(greedybits.RemoveKDigits(nines+ones, 200_000)) != ones {
			t.Error("RemoveKDigits kept a nine before the ones")
		}
	})
}

func TestSixteenWorkersNeedADPOverSubsets(t *testing.T) {
	random := rand.New(rand.NewSource(18))
	cost := matrix(16, func(int, int) int { return 1 + random.Intn(1_000_000) })
	swapped := matrix(16, func(worker, job int) int { return cost[job][worker] })
	diagonal := matrix(16, func(worker, job int) int {
		if worker == job {
			return 0
		}
		return 1_000_000
	})
	within(t, limit, func() {
		check(t, "MinAssignmentCost of the diagonal", must(greedybits.MinAssignmentCost(diagonal)), 0)
		check(t, "MinAssignmentCost", must(greedybits.MinAssignmentCost(cost)), must(greedybits.MinAssignmentCost(swapped)))
	})
}
