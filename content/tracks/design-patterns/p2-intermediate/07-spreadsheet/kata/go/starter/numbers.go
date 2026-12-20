package sheet

import (
	"math"
	"strconv"
)

// FormatNumber is given: how a value is written in a report. Whole numbers have no decimals.
func FormatNumber(value float64) string {
	if value == math.Trunc(value) && math.Abs(value) < 1e15 {
		return strconv.FormatInt(int64(value), 10)
	}
	return strconv.FormatFloat(value, 'g', -1, 64)
}
