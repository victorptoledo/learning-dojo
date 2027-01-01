package logindex_test

import (
	"fmt"
	"reflect"
	"testing"

	"dojo/logindex"
)

// must turns (answer, error) into the answer, and panics on an error.
func must[T any](answer T, err error) T {
	if err != nil {
		panic(fmt.Sprintf("unexpected error: %v", err))
	}
	return answer
}

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

// watching returns an empty log that watches these patterns.
func watching(patterns ...string) *logindex.Index {
	index := logindex.New()
	for _, pattern := range patterns {
		if err := index.Watch(pattern); err != nil {
			panic(fmt.Sprintf("Watch(%q) failed: %v", pattern, err))
		}
	}
	return index
}

func TestTheExampleOfTheReadme(t *testing.T) {
	index := watching("ERROR")
	must(index.Append("09:00 INFO start"))
	must(index.Append("09:01 ERROR disk ERROR retry"))
	must(index.Append("09:02 INFO ok"))
	must(index.Append("09:03 ERROR net"))
	if err := index.Watch("aa"); err != nil {
		t.Fatalf("Watch failed: %v", err)
	}
	check(t, "Append", must(index.Append("aaaa")), 4)
	check(t, "Count ERROR", must(index.Count("ERROR", 0, 5)), 3)
	check(t, "Count aa", must(index.Count("aa", 0, 5)), 3)
	check(t, "FirstLineWith from 0", must(index.FirstLineWith("ERROR", 0)), 1)
	check(t, "FirstLineWith from 2", must(index.FirstLineWith("ERROR", 2)), 3)
	check(t, "BusiestLine", must(index.BusiestLine("ERROR", 0, 5)), 1)
	if err := index.Replace(1, "09:01 INFO fixed"); err != nil {
		t.Fatalf("Replace failed: %v", err)
	}
	check(t, "Count after Replace", must(index.Count("ERROR", 0, 5)), 1)
	check(t, "BusiestLine after Replace", must(index.BusiestLine("ERROR", 0, 5)), 3)
	check(t, "FirstLineWith from 4", must(index.FirstLineWith("ERROR", 4)), -1)
}

func TestQuestionsNeedAWatchedPattern(t *testing.T) {
	index := logindex.New()
	must(index.Append("x"))
	if _, err := index.Count("x", 0, 1); err == nil {
		t.Error("Count accepted a pattern that is not watched")
	}
}
