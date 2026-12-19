// Package calendar reads iCalendar files and answers when people are busy. See README.md.
package calendar

import (
	"errors"
	"fmt"
	"io"
	"time"
)

// Event is one VEVENT.
type Event struct {
	UID     string
	Summary string
	Start   time.Time // in the zone of its TZID, or UTC
	End     time.Time
}

// ParseError says what is wrong and on which line (counting from 1) the property starts.
type ParseError struct {
	Line int
	Msg  string
}

func (e *ParseError) Error() string { return fmt.Sprintf("line %d: %s", e.Line, e.Msg) }

// Parse reads the VEVENTs of an iCalendar stream, in order. Other components are skipped.
func Parse(r io.Reader) ([]Event, error) {
	return nil, errors.New("todo: Parse")
}
