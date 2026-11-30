package customers

// CustomerSpec is a question about customers, as a value. The same spec is answered in memory
// by Satisfies and turned into SQL by Where. The unexported marker method closes the family to
// the six specs below.
type CustomerSpec interface {
	isCustomerSpec()
}

// IsActive asks whether the account is active.
type IsActive struct{}

// InCountry asks whether the customer lives in Country.
type InCountry struct{ Country string }

// MinOrders asks whether the customer placed at least Count orders.
type MinOrders struct{ Count int }

// And asks both questions.
type And struct{ Left, Right CustomerSpec }

// Or asks either question.
type Or struct{ Left, Right CustomerSpec }

// Not negates a question.
type Not struct{ Spec CustomerSpec }

func (IsActive) isCustomerSpec()  {}
func (InCountry) isCustomerSpec() {}
func (MinOrders) isCustomerSpec() {}
func (And) isCustomerSpec()       {}
func (Or) isCustomerSpec()        {}
func (Not) isCustomerSpec()       {}

// Satisfies is the in-memory interpreter.
func Satisfies(spec CustomerSpec, customer Customer) bool {
	switch s := spec.(type) {
	case IsActive:
		return customer.Active
	case InCountry:
		return customer.Country == s.Country
	case MinOrders:
		return customer.Orders >= s.Count
	case And:
		return Satisfies(s.Left, customer) && Satisfies(s.Right, customer)
	case Or:
		return Satisfies(s.Left, customer) || Satisfies(s.Right, customer)
	case Not:
		return !Satisfies(s.Spec, customer)
	}
	panic("CustomerSpec has exactly six kinds")
}
