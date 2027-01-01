package greedybits

// Interval is half-open, [Start, End), for meetings, and closed, [Start, End], for balloons.
type Interval struct{ Start, End int }

// MaxNonOverlapping is the most half-open intervals that do not overlap.
func MaxNonOverlapping(intervals []Interval) (int, error) {
	panic("todo max non-overlapping")
}

// MinRooms is the fewest rooms that hold every half-open meeting.
func MinRooms(meetings []Interval) (int, error) {
	panic("todo min rooms")
}

// MinArrows is the fewest arrows that burst every closed balloon.
func MinArrows(balloons []Interval) (int, error) {
	panic("todo min arrows")
}

// RemoveKDigits is the smallest number left after removing exactly k digits.
func RemoveKDigits(number string, k int) (string, error) {
	panic("todo remove k digits")
}

// SingleNumber is the value that appears once when every other appears twice.
func SingleNumber(values []int) int {
	panic("todo single number")
}

// NextSameBitCount is the smallest int above x with the same number of 1 bits.
func NextSameBitCount(x int) (int, error) {
	panic("todo next same bit count")
}

// MinAssignmentCost is the cheapest way to give n workers one of n jobs each, n at most 16.
func MinAssignmentCost(cost [][]int) (int, error) {
	panic("todo min assignment cost")
}
