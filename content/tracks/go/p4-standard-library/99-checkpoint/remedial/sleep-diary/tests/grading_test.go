package diary_test

import (
	"errors"
	"io/fs"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
	"testing/fstest"
	"time"

	"dojo/diary"
)

func lisbon(t *testing.T) *time.Location {
	t.Helper()
	zone, err := time.LoadLocation("Europe/Lisbon")
	if err != nil {
		t.Fatal(err)
	}
	return zone
}

func TestTheClockChangesCount(t *testing.T) {
	for line, want := range map[string]diary.Night{
		"2026-03-28 23:00 -> 2026-03-29 07:00": {Date: "2026-03-29", Minutes: 7 * 60},
		"2026-10-24 23:00 -> 2026-10-25 07:00": {Date: "2026-10-25", Minutes: 9 * 60},
		"2026-07-01 23:00 -> 2026-07-02 07:00": {Date: "2026-07-02", Minutes: 8 * 60},
	} {
		if got, err := diary.ParseNight(line, lisbon(t)); got != want || err != nil {
			t.Errorf("ParseNight(%q) = %+v, %v, want %+v", line, got, err, want)
		}
	}
}

func TestBadLines(t *testing.T) {
	for _, line := range []string{
		"",
		"2026-01-10 23:00",
		"2026-01-10 23:00 -> later",
		"2026-02-30 23:00 -> 2026-03-01 07:00",
		"2026-01-11 07:00 -> 2026-01-10 23:00",
		"2026-01-10 23:00 -> 2026-01-10 23:00",
	} {
		if _, err := diary.ParseNight(line, time.UTC); !errors.Is(err, diary.ErrBadLine) {
			t.Errorf("ParseNight(%q) = %v, want ErrBadLine", line, err)
		}
	}
}

func file(text string) *fstest.MapFile { return &fstest.MapFile{Data: []byte(text)} }

func TestReadEveryTextFileInOrder(t *testing.T) {
	fsys := fstest.MapFS{
		"b.txt":        file("2026-01-12 23:00 -> 2026-01-13 07:00"),
		"a.txt":        file("2026-01-10 23:00 -> 2026-01-11 07:00\r\n\n2026-01-11 23:00 -> 2026-01-12 06:00\n"),
		"notes.md":     file("not a diary"),
		"old/2025.txt": file("not read"),
	}
	got, err := diary.Read(fsys, time.UTC)
	want := []diary.Night{{"2026-01-11", 480}, {"2026-01-12", 420}, {"2026-01-13", 480}}
	if err != nil || !slices.Equal(got, want) {
		t.Errorf("Read = %v, %v, want %v", got, err, want)
	}
}

func TestReadSaysWhereTheBadLineIs(t *testing.T) {
	fsys := fstest.MapFS{"a.txt": file("2026-01-10 23:00 -> 2026-01-11 07:00\n\nslept well\n")}
	_, err := diary.Read(fsys, time.UTC)
	if !errors.Is(err, diary.ErrBadLine) || !strings.HasPrefix(err.Error(), "a.txt:3: ") {
		t.Errorf("Read = %v, want \"a.txt:3: ...\" that wraps ErrBadLine", err)
	}
}

func names(t *testing.T, dir string) []string {
	t.Helper()
	entries, err := os.ReadDir(dir)
	if err != nil {
		t.Fatal(err)
	}
	var out []string
	for _, entry := range entries {
		out = append(out, entry.Name())
	}
	return out
}

func TestWriteReplacesTheFile(t *testing.T) {
	dir := t.TempDir()
	target := filepath.Join(dir, "report.json")
	for _, step := range []struct {
		nights []diary.Night
		want   string
	}{
		{[]diary.Night{{"2026-03-29", 420}}, `[{"date":"2026-03-29","minutes":420}]` + "\n"},
		{nil, "[]\n"},
	} {
		if err := diary.Write(target, step.nights); err != nil {
			t.Fatalf("Write = %v", err)
		}
		if got, _ := os.ReadFile(target); string(got) != step.want {
			t.Errorf("the file has %q, want %q", got, step.want)
		}
	}
	if got, want := names(t, dir), []string{"report.json"}; !slices.Equal(got, want) {
		t.Errorf("the folder has %v, want %v", got, want)
	}
}

func TestWriteNeverChangesTheOldFileInPlace(t *testing.T) {
	dir := t.TempDir()
	target := filepath.Join(dir, "report.json")
	if err := os.WriteFile(target, []byte("old"), 0o600); err != nil {
		t.Fatal(err)
	}
	// A second name for the same file: it keeps the old content only when Write renames.
	other := filepath.Join(dir, "other.json")
	if err := os.Link(target, other); err != nil {
		t.Fatal(err)
	}
	if err := diary.Write(target, nil); err != nil {
		t.Fatalf("Write = %v", err)
	}
	if got, _ := os.ReadFile(other); string(got) != "old" {
		t.Errorf("the old file became %q: write a temporary file and rename it", got)
	}
}

func TestWriteCleansUpAfterAnError(t *testing.T) {
	dir := t.TempDir()
	target := filepath.Join(dir, "report.json")
	if err := os.Mkdir(target, 0o700); err != nil { // a folder in the way: the rename fails
		t.Fatal(err)
	}
	if err := diary.Write(target, nil); err == nil {
		t.Error("Write over a folder = nil, want an error")
	}
	if got, want := names(t, dir), []string{"report.json"}; !slices.Equal(got, want) {
		t.Errorf("the folder has %v, want %v", got, want)
	}
	if err := diary.Write(filepath.Join(dir, "missing", "report.json"), nil); !errors.Is(err, fs.ErrNotExist) {
		t.Errorf("Write in a missing folder = %v, want fs.ErrNotExist", err)
	}
}
