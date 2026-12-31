package birds_test

import (
	"slices"
	"testing"

	"dojo/birds"
)

var seen = []string{"robin", "robin", "owl", "robin", "crow"}

func check(t *testing.T, call string, got, want []birds.Sighting) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func TestRankBreaksTiesAlphabetically(t *testing.T) {
	check(t, "Rank(seen)", birds.Rank(seen), []birds.Sighting{{"robin", 3}, {"crow", 1}, {"owl", 1}})
	check(t, "Rank", birds.Rank([]string{"d", "b", "c", "a", "c", "a"}),
		[]birds.Sighting{{"a", 2}, {"c", 2}, {"b", 1}, {"d", 1}})
}

func TestRunsOnlyPackNeighbours(t *testing.T) {
	check(t, "Runs(seen)", birds.Runs(seen),
		[]birds.Sighting{{"robin", 2}, {"owl", 1}, {"robin", 1}, {"crow", 1}})
}

func TestRunsCountALongRun(t *testing.T) {
	check(t, "Runs", birds.Runs([]string{"owl", "owl", "owl"}), []birds.Sighting{{"owl", 3}})
}

func TestNoBirds(t *testing.T) {
	if got := birds.Rank(nil); len(got) != 0 {
		t.Errorf("Rank(nil) = %v, want none", got)
	}
	if got := birds.Runs(nil); len(got) != 0 {
		t.Errorf("Runs(nil) = %v, want none", got)
	}
	if got := birds.Without(nil, "owl"); len(got) != 0 {
		t.Errorf("Without(nil) = %v, want none", got)
	}
}

func TestWithoutKeepsTheOrder(t *testing.T) {
	if got, want := birds.Without(seen, "robin"), []string{"owl", "crow"}; !slices.Equal(got, want) {
		t.Errorf("Without(seen, robin) = %v, want %v", got, want)
	}
	if got := birds.Without(seen, "eagle"); !slices.Equal(got, seen) {
		t.Errorf("Without(seen, eagle) = %v, want %v", got, seen)
	}
}

func TestWithoutDoesNotTouchTheCallersSlice(t *testing.T) {
	input := []string{"robin", "owl", "crow"}
	got := birds.Without(input, "robin")
	if len(got) > 0 {
		got[0] = "changed"
	}
	if want := []string{"robin", "owl", "crow"}; !slices.Equal(input, want) {
		t.Errorf("the input became %v, want %v", input, want)
	}
}
