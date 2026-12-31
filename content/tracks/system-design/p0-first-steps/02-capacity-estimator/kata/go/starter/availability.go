package capacity

import (
	"time"
)

// Serial is the availability when every part is needed: they multiply.
// Availabilities are fractions: 0.999 means 99.9 %.
func Serial(parts ...float64) (float64, error) {
	panic("todo serial")
}

// Parallel is the availability when any one of the independent copies is enough.
func Parallel(each float64, copies int) (float64, error) {
	panic("todo parallel")
}

// DowntimePerYear is the downtime in a 365-day year, rounded to whole seconds.
func DowntimePerYear(availability float64) (time.Duration, error) {
	panic("todo downtime")
}
