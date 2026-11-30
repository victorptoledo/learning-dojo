package customers

import "slices"

// CustomerRepository keeps customers in memory, queried by specification. The old finders are
// one-line specs.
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
func (r CustomerRepository) FindActive() []Customer { return r.FindAll(IsActive{}) }

// FindActiveInCountry returns the active customers in country.
func (r CustomerRepository) FindActiveInCountry(country string) []Customer {
	return r.FindAll(And{IsActive{}, InCountry{country}})
}

// FindLoyalInCountry returns the active customers in country with at least minOrders orders.
func (r CustomerRepository) FindLoyalInCountry(country string, minOrders int) []Customer {
	return r.FindAll(And{And{IsActive{}, InCountry{country}}, MinOrders{minOrders}})
}

// FindDormant returns the inactive customers and those who never ordered.
func (r CustomerRepository) FindDormant() []Customer {
	return r.FindAll(Or{Not{IsActive{}}, Not{MinOrders{1}}})
}

// CountActiveOutside counts the active customers outside country.
func (r CustomerRepository) CountActiveOutside(country string) int {
	return r.Count(And{IsActive{}, Not{InCountry{country}}})
}
