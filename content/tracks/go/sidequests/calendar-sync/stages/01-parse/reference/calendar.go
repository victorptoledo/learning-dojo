// Package calendar reads iCalendar files and answers when people are busy. See README.md.
package calendar

import (
	"bufio"
	"fmt"
	"io"
	"strconv"
	"strings"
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

type property struct {
	line   int
	name   string
	params map[string]string
	value  string
}

// unfold joins folded lines: a line that starts with a space or a tab continues the last one.
func unfold(r io.Reader) ([]property, error) {
	scanner := bufio.NewScanner(r)
	scanner.Buffer(make([]byte, 64*1024), 1024*1024)
	var props []property
	var current strings.Builder
	start := 0
	flush := func() error {
		if start == 0 {
			return nil
		}
		prop, err := split(start, current.String())
		if err != nil {
			return err
		}
		props = append(props, prop)
		return nil
	}
	n := 0
	for scanner.Scan() {
		n++
		line := strings.TrimSuffix(scanner.Text(), "\r")
		if line != "" && (line[0] == ' ' || line[0] == '\t') {
			if start == 0 {
				return nil, &ParseError{n, "continuation line with nothing before it"}
			}
			current.WriteString(line[1:])
			continue
		}
		if err := flush(); err != nil {
			return nil, err
		}
		current.Reset()
		start = 0
		if line == "" {
			continue
		}
		current.WriteString(line)
		start = n
	}
	if err := scanner.Err(); err != nil {
		return nil, err
	}
	if err := flush(); err != nil {
		return nil, err
	}
	return props, nil
}

func split(line int, text string) (property, error) {
	colon := strings.IndexByte(text, ':')
	if colon < 0 {
		return property{}, &ParseError{line, "no colon"}
	}
	head, value := text[:colon], text[colon+1:]
	parts := strings.Split(head, ";")
	prop := property{line: line, name: strings.ToUpper(parts[0]), params: map[string]string{}, value: value}
	if prop.name == "" {
		return property{}, &ParseError{line, "empty property name"}
	}
	for _, param := range parts[1:] {
		key, val, ok := strings.Cut(param, "=")
		if !ok || key == "" {
			return property{}, &ParseError{line, fmt.Sprintf("bad parameter %q", param)}
		}
		prop.params[strings.ToUpper(key)] = strings.Trim(val, `"`)
	}
	return prop, nil
}

func unescape(line int, value string) (string, error) {
	var out strings.Builder
	for i := 0; i < len(value); i++ {
		c := value[i]
		if c != '\\' {
			out.WriteByte(c)
			continue
		}
		if i+1 == len(value) {
			return "", &ParseError{line, "text ends with a backslash"}
		}
		i++
		switch value[i] {
		case '\\', ';', ',':
			out.WriteByte(value[i])
		case 'n', 'N':
			out.WriteByte('\n')
		default:
			return "", &ParseError{line, fmt.Sprintf("bad escape \\%c", value[i])}
		}
	}
	return out.String(), nil
}

// dateTime reads YYYYMMDDTHHMMSS[Z] with an optional TZID parameter.
func dateTime(prop property, value string) (time.Time, error) {
	if prop.params["VALUE"] == "DATE" {
		return time.Time{}, &ParseError{prop.line, "all-day events are not supported"}
	}
	utc := strings.HasSuffix(value, "Z")
	text := strings.TrimSuffix(value, "Z")
	tzid, hasZone := prop.params["TZID"]
	var loc *time.Location
	switch {
	case utc && hasZone:
		return time.Time{}, &ParseError{prop.line, "a UTC time cannot have a TZID"}
	case utc:
		loc = time.UTC
	case hasZone:
		zone, err := time.LoadLocation(tzid)
		if err != nil || tzid == "" || tzid == "Local" {
			return time.Time{}, &ParseError{prop.line, fmt.Sprintf("unknown time zone %q", tzid)}
		}
		loc = zone
	default:
		return time.Time{}, &ParseError{prop.line, "floating time: give a TZID or a Z"}
	}
	t, err := time.ParseInLocation("20060102T150405", text, loc)
	if err != nil {
		return time.Time{}, &ParseError{prop.line, fmt.Sprintf("bad date-time %q", value)}
	}
	return t, nil
}

// duration reads the ISO 8601 durations of iCalendar: P1D, PT1H30M, P1DT2H, PT45S, P2W.
func duration(line int, value string) (time.Duration, error) {
	bad := &ParseError{line, fmt.Sprintf("bad duration %q", value)}
	rest, ok := strings.CutPrefix(value, "P")
	if !ok || rest == "" {
		return 0, bad
	}
	var total time.Duration
	inTime := false
	units := map[bool]map[byte]time.Duration{
		false: {'W': 7 * 24 * time.Hour, 'D': 24 * time.Hour},
		true:  {'H': time.Hour, 'M': time.Minute, 'S': time.Second},
	}
	for rest != "" {
		if rest[0] == 'T' && !inTime {
			inTime = true
			rest = rest[1:]
			if rest == "" {
				return 0, bad
			}
			continue
		}
		i := 0
		for i < len(rest) && rest[i] >= '0' && rest[i] <= '9' {
			i++
		}
		if i == 0 || i == len(rest) {
			return 0, bad
		}
		n, err := strconv.Atoi(rest[:i])
		unit, known := units[inTime][rest[i]]
		if err != nil || !known {
			return 0, bad
		}
		total += time.Duration(n) * unit
		rest = rest[i+1:]
	}
	return total, nil
}

// Parse reads the VEVENTs of an iCalendar stream, in order. Other components are skipped.
func Parse(r io.Reader) ([]Event, error) {
	props, err := unfold(r)
	if err != nil {
		return nil, err
	}
	var events []Event
	var stack []property // open BEGINs
	var ev *Event
	var begin int
	var hasEnd, hasDuration bool
	var length time.Duration
	for _, prop := range props {
		switch prop.name {
		case "BEGIN":
			stack = append(stack, prop)
			if strings.ToUpper(prop.value) == "VEVENT" && len(stack) == 2 {
				ev, begin, hasEnd, hasDuration, length = &Event{}, prop.line, false, false, 0
			}
			continue
		case "END":
			if len(stack) == 0 || !strings.EqualFold(stack[len(stack)-1].value, prop.value) {
				return nil, &ParseError{prop.line, fmt.Sprintf("END:%s does not close anything", prop.value)}
			}
			stack = stack[:len(stack)-1]
			if ev != nil && len(stack) == 1 {
				if err := finish(ev, begin, hasEnd, hasDuration, length); err != nil {
					return nil, err
				}
				events = append(events, *ev)
				ev = nil
			}
			continue
		}
		if ev == nil || len(stack) != 2 {
			continue // a property of the calendar or of a component inside the event
		}
		switch prop.name {
		case "UID":
			ev.UID = prop.value
		case "SUMMARY":
			if ev.Summary, err = unescape(prop.line, prop.value); err != nil {
				return nil, err
			}
		case "DTSTART":
			if ev.Start, err = dateTime(prop, prop.value); err != nil {
				return nil, err
			}
		case "DTEND":
			if ev.End, err = dateTime(prop, prop.value); err != nil {
				return nil, err
			}
			hasEnd = true
		case "DURATION":
			if length, err = duration(prop.line, prop.value); err != nil {
				return nil, err
			}
			hasDuration = true
		}
	}
	if len(stack) > 0 {
		return nil, &ParseError{stack[len(stack)-1].line, fmt.Sprintf("BEGIN:%s is never closed", stack[len(stack)-1].value)}
	}
	return events, nil
}

func finish(ev *Event, line int, hasEnd, hasDuration bool, length time.Duration) error {
	switch {
	case ev.UID == "":
		return &ParseError{line, "event without a UID"}
	case ev.Start.IsZero():
		return &ParseError{line, "event without a DTSTART"}
	case hasEnd && hasDuration:
		return &ParseError{line, "event with both DTEND and DURATION"}
	case hasDuration:
		ev.End = ev.Start.Add(length)
	case !hasEnd:
		return &ParseError{line, "event without a DTEND or DURATION"}
	}
	if !ev.End.After(ev.Start) {
		return &ParseError{line, "event ends before it starts"}
	}
	return nil
}
