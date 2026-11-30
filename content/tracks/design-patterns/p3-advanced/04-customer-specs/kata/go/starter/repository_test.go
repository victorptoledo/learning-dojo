// Characterisation tests for the finders: they pass before and after the refactoring. Keep
// them green while you move the code. (queries.go changes its API; see README.md.)
package customers_test

import (
	"slices"
	"testing"

	"dojo/customers"
)

var (
	ana = customers.Customer{Name: "ana", Country: "PT", Active: true, Orders: 12}
	bo  = customers.Customer{Name: "bo", Country: "PT", Active: true}
	cy  = customers.Customer{Name: "cy", Country: "ES", Active: true, Orders: 3}
	dee = customers.Customer{Name: "dee", Country: "PT", Orders: 40}
)

func TestFindersKeepInsertionOrder(t *testing.T) {
	r := customers.NewCustomerRepository([]customers.Customer{ana, bo, cy, dee})
	if got := r.FindActive(); !slices.Equal(got, []customers.Customer{ana, bo, cy}) {
		t.Errorf("FindActive() = %v", got)
	}
	if got := r.FindActiveInCountry("PT"); !slices.Equal(got, []customers.Customer{ana, bo}) {
		t.Errorf("FindActiveInCountry() = %v", got)
	}
	if got := r.FindLoyalInCountry("PT", 10); !slices.Equal(got, []customers.Customer{ana}) {
		t.Errorf("FindLoyalInCountry() = %v", got)
	}
}

func TestDormantCustomersAreInactiveOrNeverOrdered(t *testing.T) {
	r := customers.NewCustomerRepository([]customers.Customer{ana, bo, cy, dee})
	if got := r.FindDormant(); !slices.Equal(got, []customers.Customer{bo, dee}) {
		t.Errorf("FindDormant() = %v", got)
	}
	if got := r.CountActiveOutside("PT"); got != 1 {
		t.Errorf("CountActiveOutside() = %d", got)
	}
}
