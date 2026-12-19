# Sidequest: Calendar sync

Every calendar app exports `.ics` files (iCalendar, RFC 5545). A team drops theirs in a
shared folder; build the package that reads them and writes when everyone is busy and when
there is a free slot for a meeting. Package `calendar`, module `dojo/calendar`.

```text
BEGIN:VCALENDAR
BEGIN:VEVENT
UID:standup
SUMMARY:Stand-up\, daily
DTSTART;TZID=Europe/Lisbon:20260325T093000
DURATION:PT15M
RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR
END:VEVENT
END:VCALENDAR
```

It grows in four stages: a parser that says which line is wrong, repeating events in real
time zones, busy and free intervals as JSON, and a folder synced without leaving the folder
or half-written files.

- `go test ./...` runs your tests and the dojo's. The checks run offline with the standard
  library only; `gofmt` and `go vet` are checked too.
- Time zones come from the system's tz database (`time.LoadLocation`). Never do arithmetic on
  local times by adding hours: let `time.Date` normalise.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
