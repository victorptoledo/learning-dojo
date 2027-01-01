package autocomplete_test

import (
	"reflect"
	"testing"

	"dojo/autocomplete"
)

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func add(t *testing.T, ac *autocomplete.Trie, word string, times int) {
	t.Helper()
	if err := ac.Add(word, times); err != nil {
		t.Fatalf("Add(%q, %d) failed: %v", word, times, err)
	}
}

func TestTheExampleOfTheReadme(t *testing.T) {
	ac := autocomplete.New()
	add(t, ac, "card", 1)
	add(t, ac, "care", 3)
	add(t, ac, "cat", 5)
	add(t, ac, "car", 3)
	check(t, `CountWithPrefix("car")`, ac.CountWithPrefix("car"), 3)
	check(t, `Suggest("ca", 3)`, ac.Suggest("ca", 3), []string{"cat", "car", "care"})
	check(t, `Remove("card")`, ac.Remove("card"), true)
	check(t, "NodeCount()", ac.NodeCount(), 5)
}
