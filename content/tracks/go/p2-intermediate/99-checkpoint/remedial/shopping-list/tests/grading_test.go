package shopping_test

import (
	"bytes"
	"errors"
	"io"
	"slices"
	"strings"
	"testing"
	"testing/iotest"

	"dojo/shopping"
)

var items = []shopping.Item{{2, "olive oil"}, {12, "eggs"}, {3, "lemons"}}

func TestReadSkipsBlankLinesAndTrims(t *testing.T) {
	got, err := shopping.Read(strings.NewReader("\n  2 olive oil \n\n12   eggs\n   \n3 lemons"))
	if err != nil || !slices.Equal(got, items) {
		t.Errorf("Read = %v, %v, want %v", got, err, items)
	}
}

func TestReadNumbersTheFirstBadLine(t *testing.T) {
	for text, prefix := range map[string]string{
		"eggs":                 "line 1: ",
		"2 oil\n\nx eggs\ny a": "line 3: ",
		"0 eggs":               "line 1: ",
		"-2 eggs":              "line 1: ",
		"1.5 eggs":             "line 1: ",
		"2 oil\n12":            "line 2: ",
	} {
		got, err := shopping.Read(strings.NewReader(text))
		if err == nil || !strings.HasPrefix(err.Error(), prefix) {
			t.Errorf("Read(%q) = %v, want an error that starts with %q", text, err, prefix)
		}
		if got != nil {
			t.Errorf("Read(%q) = %v, want no items", text, got)
		}
	}
}

func TestReadReportsAReaderThatFails(t *testing.T) {
	broken := errors.New("cable unplugged")
	r := io.MultiReader(strings.NewReader("2 oil\n"), iotest.ErrReader(broken))
	if _, err := shopping.Read(r); !errors.Is(err, broken) {
		t.Errorf("Read = %v, want an error that wraps the reader's", err)
	}
}

func TestChooseAppliesEveryRule(t *testing.T) {
	short := shopping.RuleFunc(func(item shopping.Item) bool { return len(item.Name) < 5 })
	got := shopping.Choose(items, shopping.AtLeast(3), short)
	if want := []shopping.Item{{12, "eggs"}}; !slices.Equal(got, want) {
		t.Errorf("Choose = %v, want %v", got, want)
	}
	got = shopping.Choose(items, shopping.AtLeast(3))
	if want := items[1:]; !slices.Equal(got, want) {
		t.Errorf("Choose = %v, want %v", got, want)
	}
}

func TestChooseWithoutRulesKeepsEverything(t *testing.T) {
	if got := shopping.Choose(items); !slices.Equal(got, items) {
		t.Errorf("Choose = %v, want %v", got, items)
	}
}

func TestTotalWorksOnAnyType(t *testing.T) {
	if got := shopping.Total(items, func(item shopping.Item) int { return item.Quantity }); got != 17 {
		t.Errorf("Total(items) = %d, want 17", got)
	}
	if got := shopping.Total([]string{"a", "bcd"}, func(s string) int { return len(s) }); got != 4 {
		t.Errorf("Total(strings) = %d, want 4", got)
	}
}

func TestPrint(t *testing.T) {
	var out bytes.Buffer
	if err := shopping.Print(&out, items[:2]); err != nil {
		t.Fatalf("Print = %v", err)
	}
	if got, want := out.String(), "2 x olive oil\n12 x eggs\n"; got != want {
		t.Errorf("Print wrote %q, want %q", got, want)
	}
}

// brokenWriter fails every write and counts them.
type brokenWriter struct {
	err    error
	writes int
}

func (w *brokenWriter) Write([]byte) (int, error) {
	w.writes++
	return 0, w.err
}

func TestPrintStopsAtTheFirstError(t *testing.T) {
	w := &brokenWriter{err: errors.New("disk full")}
	if err := shopping.Print(w, items); !errors.Is(err, w.err) {
		t.Errorf("Print = %v, want an error that wraps the writer's", err)
	}
	if w.writes != 1 {
		t.Errorf("%d writes, want 1", w.writes)
	}
}
