// Package latency does napkin math with the latency numbers every programmer should know.
package latency

import (
	"errors"
	"fmt"
	"strconv"
)

// NS is the latency table of the lesson: one round number per row, in nanoseconds.
var NS = map[string]float64{
	"cpu_cycle":                0.3,
	"l1":                       1,
	"l2":                       4,
	"l3":                       15,
	"ram":                      100,
	"ssd_read_4k":              100_000,
	"dc_round_trip":            500_000,
	"disk_seek":                10_000_000,
	"transatlantic_round_trip": 150_000_000,
}

// A Step is one line of a plan: an operation of the table and how many times it runs.
type Step struct {
	Operation string
	Count     int
}

// Cost returns the total cost of a plan, in nanoseconds.
func Cost(plan []Step) (float64, error) {
	total := 0.0
	for _, step := range plan {
		ns, known := NS[step.Operation]
		if !known {
			return 0, fmt.Errorf("unknown operation %q", step.Operation)
		}
		if step.Count < 0 {
			return 0, fmt.Errorf("negative count for %s: %d", step.Operation, step.Count)
		}
		total += float64(step.Count) * ns
	}
	return total, nil
}

// Human formats a duration with three significant digits in ns, µs, ms or s.
func Human(ns float64) (string, error) {
	if ns < 0 {
		return "", errors.New("a duration cannot be negative")
	}
	value := round(ns)
	for _, unit := range []string{"ns", "µs", "ms"} {
		if value < 1000 {
			return format(value) + " " + unit, nil
		}
		value = round(value / 1000)
	}
	return format(value) + " s", nil
}

// Bottleneck returns the operation that costs the most, and its share of the total.
func Bottleneck(plan []Step) (operation string, share float64, err error) {
	total, err := Cost(plan)
	if err != nil {
		return "", 0, err
	}
	if total == 0 {
		return "", 0, errors.New("the plan costs nothing")
	}
	costs := map[string]float64{}
	for _, step := range plan {
		costs[step.Operation] += float64(step.Count) * NS[step.Operation]
	}
	// the order of a map is random, so walk the plan to let the first of equal operations win
	for _, step := range plan {
		if operation == "" || costs[step.Operation] > costs[operation] {
			operation = step.Operation
		}
	}
	return operation, costs[operation] / total, nil
}

// round keeps three significant digits.
func round(value float64) float64 {
	rounded, _ := strconv.ParseFloat(strconv.FormatFloat(value, 'g', 3, 64), 64)
	return rounded
}

func format(value float64) string {
	return strconv.FormatFloat(value, 'f', -1, 64)
}
