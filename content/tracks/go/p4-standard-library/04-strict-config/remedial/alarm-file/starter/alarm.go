// Package alarm loads and saves the settings of an alarm clock.
package alarm

import (
	"errors"
	"io"
)

// Errors a caller can look for with errors.Is.
var (
	ErrBadClock     = errors.New("time must look like 07:30")
	ErrTrailingData = errors.New("data after the alarm")
	ErrNoTime       = errors.New("time is required")
)

// DefaultSnooze is used when the file does not say.
const DefaultSnooze = 9

// Clock is a time of day, in minutes since midnight.
type Clock int

// MarshalText writes the clock as "07:30".
func (c Clock) MarshalText() ([]byte, error) {
	panic("todo: write MarshalText")
}

// UnmarshalText reads a clock written as "07:30".
func (c *Clock) UnmarshalText(text []byte) error {
	panic("todo: write UnmarshalText")
}

// Alarm is the content of the file. todo: the struct tags.
type Alarm struct {
	Time   *Clock
	Label  string
	Snooze *int
}

// Load reads one alarm and refuses anything it does not know.
func Load(r io.Reader) (Alarm, error) {
	panic("todo: write Load")
}

// Save writes the alarm as one line of JSON.
func Save(w io.Writer, a Alarm) error {
	panic("todo: write Save")
}
