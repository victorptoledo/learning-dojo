// Package alarm loads and saves the settings of an alarm clock.
package alarm

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"time"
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
	return fmt.Appendf(nil, "%02d:%02d", c/60, c%60), nil
}

// UnmarshalText reads a clock written as "07:30".
func (c *Clock) UnmarshalText(text []byte) error {
	at, err := time.Parse("15:04", string(text))
	// time.Parse also accepts "7:30".
	if err != nil || len(text) != len("07:30") {
		return fmt.Errorf("%q: %w", text, ErrBadClock)
	}
	*c = Clock(at.Hour()*60 + at.Minute())
	return nil
}

// Alarm is the content of the file.
type Alarm struct {
	Time   *Clock `json:"time"`
	Label  string `json:"label,omitempty"`
	Snooze *int   `json:"snooze,omitempty"`
}

// Load reads one alarm and refuses anything it does not know.
func Load(r io.Reader) (Alarm, error) {
	decoder := json.NewDecoder(r)
	decoder.DisallowUnknownFields()
	var a Alarm
	if err := decoder.Decode(&a); err != nil {
		return Alarm{}, fmt.Errorf("load alarm: %w", err)
	}
	if err := decoder.Decode(new(json.RawMessage)); !errors.Is(err, io.EOF) {
		return Alarm{}, ErrTrailingData
	}
	if a.Time == nil {
		return Alarm{}, ErrNoTime
	}
	if a.Snooze == nil {
		a.Snooze = new(DefaultSnooze)
	}
	return a, nil
}

// Save writes the alarm as one line of JSON.
func Save(w io.Writer, a Alarm) error {
	return json.NewEncoder(w).Encode(a)
}
