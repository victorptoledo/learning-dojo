package dojo_test

import (
	"strings"
	"testing"
)

func wantNoUses(t *testing.T, users, forbidden func(string) bool) {
	t.Helper()
	graph := gradingScan("dojo/rentals")
	if graph["dojo/rentals/booking"] == nil {
		t.Fatal("the scan found no package dojo/rentals/booking")
	}
	for pkg, uses := range graph {
		for _, used := range uses {
			if users(pkg) && forbidden(used) {
				t.Errorf("%s -> %s", pkg, used)
			}
		}
	}
}

func TestStructureOnlyTheACLAndTheRootUseTheLegacyCRM(t *testing.T) {
	wantNoUses(t,
		func(pkg string) bool { return pkg != "dojo/rentals/booking/acl" && pkg != "dojo/rentals" },
		func(used string) bool { return strings.HasPrefix(used, "dojo/legacy") })
}

func TestStructureTheBookingDomainKnowsNeitherTheACLNorBillingsInsides(t *testing.T) {
	wantNoUses(t,
		func(pkg string) bool { return pkg == "dojo/rentals/booking" },
		func(used string) bool {
			return strings.HasPrefix(used, "dojo/rentals/booking/") || strings.HasPrefix(used, "dojo/rentals/billing/")
		})
}

func TestStructureBillingKnowsNothingOfBooking(t *testing.T) {
	wantNoUses(t,
		func(pkg string) bool { return strings.HasPrefix(pkg, "dojo/rentals/billing") },
		func(used string) bool { return strings.HasPrefix(used, "dojo/rentals/booking") })
}
