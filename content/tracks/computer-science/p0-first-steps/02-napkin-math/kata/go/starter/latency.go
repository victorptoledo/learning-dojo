// Package latency does napkin math with the latency numbers every programmer should know.
package latency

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
	panic("todo add up count * latency for each step")
}

// Human formats a duration with three significant digits in ns, µs, ms or s.
func Human(ns float64) (string, error) {
	panic("todo round, then pick the unit")
}

// Bottleneck returns the operation that costs the most, and its share of the total.
func Bottleneck(plan []Step) (operation string, share float64, err error) {
	panic("todo find the dominant step")
}
