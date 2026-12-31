package textsearch_test

import (
	"fmt"
	"reflect"
	"testing"

	"dojo/textsearch"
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

func TestPrefixFunctionAndOverlappingMatches(t *testing.T) {
	check(t, "PrefixFunction ababaca", textsearch.PrefixFunction("ababaca"), []int{0, 0, 1, 2, 3, 0, 1})
	check(t, "FindAll aaaa aa", must(textsearch.FindAll("aaaa", "aa")), []int{0, 1, 2})
	check(t, "FindAll xyababab abab", must(textsearch.FindAll("xyababab", "abab")), []int{2, 4})
}

func TestPeriods(t *testing.T) {
	for s, want := range map[string]int{"abcabcabc": 3, "abcab": 5, "zzzz": 1} {
		check(t, "SmallestPeriod "+s, textsearch.SmallestPeriod(s), want)
	}
}

func TestManyPatternsAndRepeats(t *testing.T) {
	counts := must(textsearch.CountAll("banana", []string{"ana", "nan", "xyz"}))
	check(t, "CountAll banana", counts, map[string]int{"ana": 2, "nan": 1, "xyz": 0})
	check(t, "LongestRepeated banana", textsearch.LongestRepeated("banana"), "ana")
	check(t, "LongestRepeated abc", textsearch.LongestRepeated("abc"), "")
}
