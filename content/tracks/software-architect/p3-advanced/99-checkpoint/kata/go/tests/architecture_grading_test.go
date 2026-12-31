package dojo_test

import (
	"slices"
	"strings"
	"testing"
)

func wantAppImports(t *testing.T, pkg string, allowed ...string) {
	t.Helper()
	graph := gradingScan("dojo/travel")
	if graph["dojo/travel/trip"] == nil {
		t.Fatal("the scan found no package dojo/travel/trip")
	}
	for _, used := range graph[pkg] {
		if strings.HasPrefix(used, "dojo/") && !slices.Contains(allowed, used) {
			t.Errorf("%s must not import %s", pkg, used)
		}
	}
}

func TestStructureTheTripUsesNothingElseOfTheApp(t *testing.T) {
	wantAppImports(t, "dojo/travel/trip")
}

func TestStructureTheMessagesKnowOnlyTheTrip(t *testing.T) {
	wantAppImports(t, "dojo/travel/suppliers", "dojo/travel/trip")
}

func TestStructureOnlyTheCompositionRootKnowsWhereTripsAreKept(t *testing.T) {
	for pkg, uses := range gradingScan("dojo/travel") {
		if pkg != "dojo/travel" && slices.Contains(uses, "dojo/travel/memory") {
			t.Errorf("%s must not import dojo/travel/memory", pkg)
		}
	}
}
