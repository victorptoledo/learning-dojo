// Package diary turns text files about sleep into a JSON report.
package diary

import (
	"errors"
	"io/fs"
	"time"
)

// ErrBadLine is wrapped by the error of a line that is not a night.
var ErrBadLine = errors.New("want 2006-01-02 15:04 -> 2006-01-02 15:04")

// Night is one night of sleep. todo: the struct tags.
type Night struct {
	Date    string // the local date of the morning, as 2006-01-02
	Minutes int
}

// ParseNight reads one line, with both times local to zone.
func ParseNight(line string, zone *time.Location) (Night, error) {
	return Night{}, errors.New("todo: write ParseNight")
}

// Read returns the nights in the .txt files at the root of fsys.
func Read(fsys fs.FS, zone *time.Location) ([]Night, error) {
	return nil, errors.New("todo: write Read")
}

// Write replaces the file at path with the nights as JSON.
func Write(path string, nights []Night) error {
	return errors.New("todo: write Write")
}
