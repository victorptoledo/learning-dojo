package capacity

import (
	"errors"
	"fmt"
	"math"
	"time"
)

const secondsPerYear = 365 * 86_400

// Serial is the availability when every part is needed: they multiply.
// Availabilities are fractions: 0.999 means 99.9 %.
func Serial(parts ...float64) (float64, error) {
	if len(parts) == 0 {
		return 0, errors.New("at least one part is needed")
	}
	result := 1.0
	for _, part := range parts {
		if err := checkFraction(part); err != nil {
			return 0, err
		}
		result *= part
	}
	return result, nil
}

// Parallel is the availability when any one of the independent copies is enough.
func Parallel(each float64, copies int) (float64, error) {
	if copies < 1 {
		return 0, errors.New("at least one copy is needed")
	}
	if err := checkFraction(each); err != nil {
		return 0, err
	}
	return 1 - math.Pow(1-each, float64(copies)), nil
}

// DowntimePerYear is the downtime in a 365-day year, rounded to whole seconds.
func DowntimePerYear(availability float64) (time.Duration, error) {
	if err := checkFraction(availability); err != nil {
		return 0, err
	}
	return time.Duration(math.Round((1-availability)*secondsPerYear)) * time.Second, nil
}

func checkFraction(value float64) error {
	if value >= 0 && value <= 1 {
		return nil
	}
	return fmt.Errorf("an availability is a fraction between 0 and 1: %v", value)
}
