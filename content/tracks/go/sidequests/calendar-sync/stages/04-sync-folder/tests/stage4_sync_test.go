package calendar_test

import (
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"dojo/calendar"
)

func writeFile(t *testing.T, dir, name, text string) {
	t.Helper()
	if err := os.WriteFile(filepath.Join(dir, name), []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
}

func TestSyncWritesBusyJSON(t *testing.T) {
	dir := t.TempDir()
	writeFile(t, dir, "team.ics", team)
	writeFile(t, dir, "me.ics", vevent("UID:dentist", "DTSTART:20260303T150000Z", "DURATION:PT1H"))
	writeFile(t, dir, "notes.txt", "not a calendar")
	os.Mkdir(filepath.Join(dir, "old.ics"), 0o755) // a folder, not a file
	report, changed, err := calendar.SyncDir(dir, at(3, 8, 0), at(3, 18, 0), time.Hour)
	if err != nil || !changed {
		t.Fatalf("SyncDir = %v, %v", changed, err)
	}
	intervals(t, report.Busy, at(3, 9, 0), at(3, 11, 0), at(3, 15, 0), at(3, 16, 0), at(3, 17, 0), at(3, 18, 0))
	intervals(t, report.Free, at(3, 8, 0), at(3, 9, 0), at(3, 11, 0), at(3, 15, 0), at(3, 16, 0), at(3, 17, 0))
	data, err := os.ReadFile(filepath.Join(dir, "busy.json"))
	if err != nil {
		t.Fatal(err)
	}
	if !strings.HasSuffix(string(data), "}\n") || !strings.Contains(string(data), "\n  \"busy\": [") {
		t.Errorf("busy.json should be indented by two spaces and end in a newline:\n%s", data)
	}
	var back map[string]any
	if err := json.Unmarshal(data, &back); err != nil || back["from"] != "2026-03-03T08:00:00Z" {
		t.Errorf("busy.json = %s (%v)", data, err)
	}
	entries, _ := os.ReadDir(dir)
	for _, entry := range entries {
		if strings.HasSuffix(entry.Name(), ".tmp") {
			t.Errorf("temporary file left: %s", entry.Name())
		}
	}
}

func TestASecondSyncChangesNothing(t *testing.T) {
	dir := t.TempDir()
	writeFile(t, dir, "team.ics", team)
	if _, changed, err := calendar.SyncDir(dir, at(3, 8, 0), at(3, 18, 0), time.Hour); err != nil || !changed {
		t.Fatalf("first sync = %v, %v", changed, err)
	}
	info, _ := os.Stat(filepath.Join(dir, "busy.json"))
	if _, changed, err := calendar.SyncDir(dir, at(3, 8, 0), at(3, 18, 0), time.Hour); err != nil || changed {
		t.Fatalf("second sync = %v, %v", changed, err)
	}
	again, _ := os.Stat(filepath.Join(dir, "busy.json"))
	if !again.ModTime().Equal(info.ModTime()) {
		t.Error("an unchanged report must not rewrite busy.json")
	}
	writeFile(t, dir, "extra.ics", vevent("UID:new", "DTSTART:20260303T120000Z", "DURATION:PT1H"))
	if _, changed, err := calendar.SyncDir(dir, at(3, 8, 0), at(3, 18, 0), time.Hour); err != nil || !changed {
		t.Fatalf("after a change = %v, %v", changed, err)
	}
}

func TestAnEmptyFolderHasAnEmptyBusyList(t *testing.T) {
	dir := t.TempDir()
	if _, _, err := calendar.SyncDir(dir, at(3, 8, 0), at(3, 9, 0), time.Hour); err != nil {
		t.Fatal(err)
	}
	data, _ := os.ReadFile(filepath.Join(dir, "busy.json"))
	if !strings.Contains(string(data), `"busy": []`) {
		t.Errorf("busy must be [] rather than null:\n%s", data)
	}
}

func TestErrorsNameTheFileAndKeepTheParseError(t *testing.T) {
	dir := t.TempDir()
	writeFile(t, dir, "broken.ics", "BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:x\n")
	writeFile(t, dir, "busy.json", "old report\n")
	_, _, err := calendar.SyncDir(dir, at(3, 8, 0), at(3, 9, 0), time.Hour)
	var perr *calendar.ParseError
	if err == nil || !strings.HasPrefix(err.Error(), "broken.ics: line 2:") || !errors.As(err, &perr) {
		t.Fatalf("got %v", err)
	}
	if data, _ := os.ReadFile(filepath.Join(dir, "busy.json")); string(data) != "old report\n" {
		t.Error("a failed sync must leave busy.json alone")
	}
	if _, _, err := calendar.SyncDir(filepath.Join(dir, "missing"), at(3, 8, 0), at(3, 9, 0), time.Hour); err == nil {
		t.Error("a missing folder is an error")
	}
}

func TestLinksOutOfTheFolderAreRefused(t *testing.T) {
	outside := t.TempDir()
	writeFile(t, outside, "secret.ics", team)
	dir := t.TempDir()
	if err := os.Symlink(filepath.Join(outside, "secret.ics"), filepath.Join(dir, "link.ics")); err != nil {
		t.Skip("symlinks not available:", err)
	}
	_, _, err := calendar.SyncDir(dir, at(3, 8, 0), at(3, 9, 0), time.Hour)
	if err == nil || !strings.HasPrefix(err.Error(), "link.ics: ") {
		t.Fatalf("a link out of the folder must be refused, got %v", err)
	}
	writeFile(t, dir, "real.ics", team)
	os.Remove(filepath.Join(dir, "link.ics"))
	if err := os.Symlink("real.ics", filepath.Join(dir, "inside.ics")); err != nil {
		t.Fatal(err)
	}
	if _, _, err := calendar.SyncDir(dir, at(3, 8, 0), at(3, 18, 0), time.Hour); err != nil {
		t.Fatalf("a link inside the folder is fine, got %v", err)
	}
}
