// Package calendar reads iCalendar files and answers when people are busy. See README.md.
package calendar

import (
	"bufio"
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path"
	"slices"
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
	Rule    *Rule       // nil when the event does not repeat
	Except  []time.Time // EXDATE: starts that do not happen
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
		case "RRULE":
			if ev.Rule, err = parseRule(prop.line, prop.value); err != nil {
				return nil, err
			}
		case "EXDATE":
			for _, value := range strings.Split(prop.value, ",") {
				t, err := dateTime(prop, value)
				if err != nil {
					return nil, err
				}
				ev.Except = append(ev.Except, t)
			}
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

// Rule is the part of an RRULE this package understands.
type Rule struct {
	Freq     string         // "DAILY" or "WEEKLY"
	Interval int            // 1 when not given
	ByDay    []time.Weekday // WEEKLY only; the start's weekday when not given
	Count    int            // 0: no count
	Until    time.Time      // zero: no end
}

var weekdays = map[string]time.Weekday{"MO": time.Monday, "TU": time.Tuesday, "WE": time.Wednesday,
	"TH": time.Thursday, "FR": time.Friday, "SA": time.Saturday, "SU": time.Sunday}

func parseRule(line int, value string) (*Rule, error) {
	rule := &Rule{Interval: 1}
	seen := map[string]bool{}
	for _, part := range strings.Split(value, ";") {
		key, val, ok := strings.Cut(part, "=")
		key = strings.ToUpper(key)
		if !ok || val == "" || seen[key] {
			return nil, &ParseError{line, fmt.Sprintf("bad RRULE part %q", part)}
		}
		seen[key] = true
		switch key {
		case "FREQ":
			if val != "DAILY" && val != "WEEKLY" {
				return nil, &ParseError{line, fmt.Sprintf("unsupported FREQ %q", val)}
			}
			rule.Freq = val
		case "INTERVAL", "COUNT":
			n, err := strconv.Atoi(val)
			if err != nil || n < 1 {
				return nil, &ParseError{line, fmt.Sprintf("bad %s %q", key, val)}
			}
			if key == "COUNT" {
				rule.Count = n
			} else {
				rule.Interval = n
			}
		case "UNTIL":
			t, err := time.Parse("20060102T150405Z", val)
			if err != nil {
				return nil, &ParseError{line, fmt.Sprintf("bad UNTIL %q: use UTC", val)}
			}
			rule.Until = t
		case "BYDAY":
			for _, day := range strings.Split(val, ",") {
				weekday, ok := weekdays[day]
				if !ok || slices.Contains(rule.ByDay, weekday) {
					return nil, &ParseError{line, fmt.Sprintf("bad BYDAY %q", day)}
				}
				rule.ByDay = append(rule.ByDay, weekday)
			}
		default:
			return nil, &ParseError{line, fmt.Sprintf("unsupported RRULE part %s", key)}
		}
	}
	switch {
	case rule.Freq == "":
		return nil, &ParseError{line, "RRULE without FREQ"}
	case rule.Count > 0 && !rule.Until.IsZero():
		return nil, &ParseError{line, "RRULE with both COUNT and UNTIL"}
	case rule.ByDay != nil && rule.Freq != "WEEKLY":
		return nil, &ParseError{line, "BYDAY needs FREQ=WEEKLY"}
	}
	return rule, nil
}

// Occurrence is one time an event happens.
type Occurrence struct {
	Start, End time.Time
}

// Occurrences returns, in order, the occurrences that overlap [from, to). Repeats keep the
// wall-clock time of the start in its zone, across daylight saving changes.
func (e Event) Occurrences(from, to time.Time) []Occurrence {
	length := e.End.Sub(e.Start)
	var out []Occurrence
	emit := func(start time.Time) {
		if slices.ContainsFunc(e.Except, start.Equal) {
			return
		}
		end := start.Add(length)
		if start.Before(to) && end.After(from) {
			out = append(out, Occurrence{start, end})
		}
	}
	if e.Rule == nil {
		emit(e.Start)
		return out
	}
	r := e.Rule
	loc := e.Start.Location()
	y, m, d := e.Start.Date()
	hh, mm, ss := e.Start.Clock()
	at := func(dayOffset int) time.Time {
		return time.Date(y, m, d+dayOffset, hh, mm, ss, e.Start.Nanosecond(), loc)
	}
	days := r.ByDay
	if r.Freq == "WEEKLY" && days == nil {
		days = []time.Weekday{e.Start.Weekday()}
	}
	// Monday of the start's week, as an offset in days from the start's date.
	monday := -((int(e.Start.Weekday()) + 6) % 7)
	count := 0
	for period := 0; ; period++ {
		var starts []time.Time
		if r.Freq == "DAILY" {
			starts = []time.Time{at(period * r.Interval)}
		} else {
			for offset := 0; offset < 7; offset++ {
				t := at(monday + period*7*r.Interval + offset)
				if slices.Contains(days, t.Weekday()) && !t.Before(e.Start) {
					starts = append(starts, t)
				}
			}
		}
		for _, start := range starts {
			if (r.Count > 0 && count == r.Count) || (!r.Until.IsZero() && start.After(r.Until)) || !start.Before(to) {
				return out
			}
			count++
			emit(start)
		}
	}
}

// Interval is a stretch of time, [Start, End). Its JSON form is RFC 3339 in UTC.
type Interval struct {
	Start, End time.Time
}

func (i Interval) MarshalJSON() ([]byte, error) {
	return json.Marshal(struct {
		Start string `json:"start"`
		End   string `json:"end"`
	}{i.Start.UTC().Format(time.RFC3339), i.End.UTC().Format(time.RFC3339)})
}

// Busy merges every occurrence of the events that overlaps [from, to), clipped to it.
// Intervals that overlap or touch become one.
func Busy(events []Event, from, to time.Time) []Interval {
	var all []Interval
	for _, ev := range events {
		for _, o := range ev.Occurrences(from, to) {
			all = append(all, Interval{maxTime(o.Start, from), minTime(o.End, to)})
		}
	}
	slices.SortFunc(all, func(a, b Interval) int { return a.Start.Compare(b.Start) })
	var merged []Interval
	for _, in := range all {
		if n := len(merged); n > 0 && !in.Start.After(merged[n-1].End) {
			merged[n-1].End = maxTime(merged[n-1].End, in.End)
			continue
		}
		merged = append(merged, in)
	}
	return merged
}

// Free is the gaps of at least min between the busy intervals, inside [from, to).
func Free(busy []Interval, from, to time.Time, min time.Duration) []Interval {
	var free []Interval
	cursor := from
	for _, b := range append(slices.Clone(busy), Interval{to, to}) {
		if b.Start.Sub(cursor) >= min && b.Start.After(cursor) {
			free = append(free, Interval{cursor, b.Start})
		}
		cursor = maxTime(cursor, b.End)
	}
	return free
}

// Report is what a sync writes.
type Report struct {
	From time.Time  `json:"from"`
	To   time.Time  `json:"to"`
	Busy []Interval `json:"busy"`
	Free []Interval `json:"free,omitempty"`
}

func maxTime(a, b time.Time) time.Time {
	if a.After(b) {
		return a
	}
	return b
}

func minTime(a, b time.Time) time.Time {
	if a.Before(b) {
		return a
	}
	return b
}

// SyncDir reads every *.ics file of dir (not its subfolders), and writes the busy and free
// time of [from, to) as busy.json in dir, atomically. Only paths inside dir are opened.
// changed reports whether busy.json is new or different.
func SyncDir(dir string, from, to time.Time, minFree time.Duration) (report Report, changed bool, err error) {
	root, err := os.OpenRoot(dir)
	if err != nil {
		return Report{}, false, err
	}
	defer root.Close()
	entries, err := fs.ReadDir(root.FS(), ".")
	if err != nil {
		return Report{}, false, err
	}
	var events []Event
	for _, entry := range entries {
		if entry.IsDir() || path.Ext(entry.Name()) != ".ics" {
			continue
		}
		parsed, err := parseFile(root, entry.Name())
		if err != nil {
			return Report{}, false, fmt.Errorf("%s: %w", entry.Name(), err)
		}
		events = append(events, parsed...)
	}
	busy := Busy(events, from, to)
	report = Report{From: from.UTC(), To: to.UTC(), Busy: busy, Free: Free(busy, from, to, minFree)}
	if report.Busy == nil {
		report.Busy = []Interval{}
	}
	data, err := json.MarshalIndent(report, "", "  ")
	if err != nil {
		return Report{}, false, err
	}
	data = append(data, '\n')
	old, err := root.ReadFile("busy.json")
	if err == nil && bytes.Equal(old, data) {
		return report, false, nil
	}
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
		return Report{}, false, err
	}
	if err := writeAtomic(root, "busy.json", data); err != nil {
		return Report{}, false, err
	}
	return report, true, nil
}

func parseFile(root *os.Root, name string) ([]Event, error) {
	file, err := root.Open(name)
	if err != nil {
		return nil, err
	}
	defer file.Close()
	return Parse(file)
}

func writeAtomic(root *os.Root, name string, data []byte) (err error) {
	tmp := name + ".tmp"
	file, err := root.OpenFile(tmp, os.O_WRONLY|os.O_CREATE|os.O_TRUNC, 0o644)
	if err != nil {
		return err
	}
	defer func() {
		if err != nil {
			root.Remove(tmp)
		}
	}()
	if _, err := file.Write(data); err != nil {
		file.Close()
		return err
	}
	if err := file.Sync(); err != nil {
		file.Close()
		return err
	}
	if err := file.Close(); err != nil {
		return err
	}
	return root.Rename(tmp, name)
}
