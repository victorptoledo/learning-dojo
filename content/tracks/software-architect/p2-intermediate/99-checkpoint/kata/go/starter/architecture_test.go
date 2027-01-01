package dojo_test

import (
	"strings"
	"testing"

	"dojo/fitness"
)

func TestStructureBookingKnowsNeitherTheCRMNorBillingsInsides(t *testing.T) {
	for _, used := range fitness.Scan("dojo/rentals")["dojo/rentals/booking"] {
		if strings.HasPrefix(used, "dojo/legacy/") || strings.HasPrefix(used, "dojo/rentals/billing/") {
			t.Errorf("rentals/booking must not import %s", used)
		}
	}
}
