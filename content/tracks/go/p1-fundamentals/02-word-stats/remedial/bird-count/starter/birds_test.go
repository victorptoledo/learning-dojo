package birds_test

import (
	"slices"
	"testing"

	"dojo/birds"
)

func TestRankPutsTheMostSeenFirst(t *testing.T) {
	got := birds.Rank([]string{"owl", "robin", "robin"})
	want := []birds.Sighting{{Bird: "robin", Count: 2}, {Bird: "owl", Count: 1}}
	if !slices.Equal(got, want) {
		t.Errorf("Rank = %v, want %v", got, want)
	}
}
