// Package diary turns text files about sleep into a JSON report.
package diary

import (
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path"
	"path/filepath"
	"strings"
	"time"
)

// ErrBadLine is wrapped by the error of a line that is not a night.
var ErrBadLine = errors.New("want 2006-01-02 15:04 -> 2006-01-02 15:04")

const layout = "2006-01-02 15:04"

// Night is one night of sleep.
type Night struct {
	Date    string `json:"date"` // the local date of the morning, as 2006-01-02
	Minutes int    `json:"minutes"`
}

// ParseNight reads one line, with both times local to zone.
func ParseNight(line string, zone *time.Location) (Night, error) {
	from, to, _ := strings.Cut(strings.TrimSpace(line), " -> ")
	start, startErr := time.ParseInLocation(layout, from, zone)
	end, endErr := time.ParseInLocation(layout, to, zone)
	if startErr != nil || endErr != nil || !end.After(start) {
		return Night{}, fmt.Errorf("%q: %w", line, ErrBadLine)
	}
	return Night{
		Date:    end.Format(time.DateOnly),
		Minutes: int(end.Sub(start) / time.Minute),
	}, nil
}

// Read returns the nights in the .txt files at the root of fsys.
func Read(fsys fs.FS, zone *time.Location) ([]Night, error) {
	entries, err := fs.ReadDir(fsys, ".") // sorted by name
	if err != nil {
		return nil, fmt.Errorf("read diary: %w", err)
	}
	var nights []Night
	for _, entry := range entries {
		if entry.IsDir() || path.Ext(entry.Name()) != ".txt" {
			continue
		}
		content, err := fs.ReadFile(fsys, entry.Name())
		if err != nil {
			return nil, fmt.Errorf("read diary: %w", err)
		}
		number := 0
		for line := range strings.Lines(string(content)) {
			number++
			if strings.TrimSpace(line) == "" {
				continue
			}
			night, err := ParseNight(line, zone)
			if err != nil {
				return nil, fmt.Errorf("%s:%d: %w", entry.Name(), number, err)
			}
			nights = append(nights, night)
		}
	}
	return nights, nil
}

// Write replaces the file at path with the nights as JSON.
func Write(path string, nights []Night) (err error) {
	if nights == nil {
		nights = []Night{} // null would surprise a reader that expects a list
	}
	content, err := json.Marshal(nights)
	if err != nil {
		return fmt.Errorf("write diary: %w", err)
	}
	temp, err := os.CreateTemp(filepath.Dir(path), ".diary-*")
	if err != nil {
		return fmt.Errorf("write diary: %w", err)
	}
	defer func() {
		if err != nil {
			_ = os.Remove(temp.Name())
		}
	}()
	_, writeErr := temp.Write(append(content, '\n'))
	if err := errors.Join(writeErr, temp.Close()); err != nil {
		return fmt.Errorf("write diary: %w", err)
	}
	if err := os.Rename(temp.Name(), path); err != nil {
		return fmt.Errorf("write diary: %w", err)
	}
	return nil
}
