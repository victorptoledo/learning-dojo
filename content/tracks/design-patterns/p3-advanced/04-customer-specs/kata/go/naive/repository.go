package customers

import "slices"

// CustomerRepository is naive: FindAll and Count use the specs, but the old finders were left
// as they were, each repeating the conditions. The structure tests must catch it.
type CustomerRepository struct {
	customers []Customer
}

// NewCustomerRepository keeps a copy of customers.
func NewCustomerRepository(customers []Customer) CustomerRepository {
	return CustomerRepository{customers: slices.Clone(customers)}
}

// FindAll returns the customers that satisfy spec, in insertion order.
func (r CustomerRepository) FindAll(spec CustomerSpec) []Customer {
	return slices.DeleteFunc(slices.Clone(r.customers), func(customer Customer) bool {
		return !Satisfies(spec, customer)
	})
}

// Count is how many customers satisfy spec.
func (r CustomerRepository) Count(spec CustomerSpec) int { return len(r.FindAll(spec)) }

// FindActive returns the active customers.
func (r CustomerRepository) FindActive() []Customer {
	var found []Customer
	for _, c := range r.customers {
		if c.Active {
			found = append(found, c)
		}
	}
	return found
}

// FindActiveInCountry returns the active customers in country.
func (r CustomerRepository) FindActiveInCountry(country string) []Customer {
	var found []Customer
	for _, c := range r.customers {
		if c.Active && c.Country == country {
			found = append(found, c)
		}
	}
	return found
}

// FindLoyalInCountry returns the active customers in country with at least minOrders orders.
func (r CustomerRepository) FindLoyalInCountry(country string, minOrders int) []Customer {
	var found []Customer
	for _, c := range r.customers {
		if c.Active && c.Country == country && c.Orders >= minOrders {
			found = append(found, c)
		}
	}
	return found
}

// FindDormant returns the inactive customers and those who never ordered.
func (r CustomerRepository) FindDormant() []Customer {
	var found []Customer
	for _, c := range r.customers {
		if !c.Active || c.Orders < 1 {
			found = append(found, c)
		}
	}
	return found
}

// CountActiveOutside counts the active customers outside country.
func (r CustomerRepository) CountActiveOutside(country string) int {
	count := 0
	for _, c := range r.customers {
		if c.Active && c.Country != country {
			count++
		}
	}
	return count
}
