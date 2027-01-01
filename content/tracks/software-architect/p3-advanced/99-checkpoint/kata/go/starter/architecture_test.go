package dojo_test

import (
	"slices"
	"testing"

	"dojo/fitness"
)

func TestStructureTheSagaDoesNotKnowWhereTripsAreKept(t *testing.T) {
	if slices.Contains(fitness.Scan("dojo/travel")["dojo/travel/saga"], "dojo/travel/memory") {
		t.Error("travel/saga must not import travel/memory")
	}
}
