package customers_test

import (
	"testing"

	"dojo/customers"
)

// What the mobile app (still on the first version of the API) relies on. It is a consumer contract:
// every expectation here must keep passing, whatever the server becomes.

func TestReadsACustomerWithNameEmailPhoneAndStatus(t *testing.T) {
	send(t, customers.NewHandler(customers.NewStore()), "GET", "/customers/1", "").wantStatus(200).
		want(1, "id").
		want("Ada Lovelace", "name").
		want("ada@example.com", "email").
		want("+44 20 7946 0001", "phone").
		want("ACTIVE", "status")
}

func TestTheEmailIsThePrimaryOne(t *testing.T) {
	send(t, customers.NewHandler(customers.NewStore()), "GET", "/customers/2", "").want("linus@example.org", "email")
}

func TestTheStatusIsOneOfTheTwoValuesTheAppKnows(t *testing.T) {
	send(t, customers.NewHandler(customers.NewStore()), "GET", "/customers/3", "").want("INACTIVE", "status")
}

func TestSignsUpACustomerWithNameEmailAndPhone(t *testing.T) {
	signup := `{"name": "Alan Turing", "email": "alan@example.com", "phone": "+44 161 000 0000"}`
	send(t, customers.NewHandler(customers.NewStore()), "POST", "/customers", signup).wantStatus(201).
		wantHeader("Location", "/customers/4").
		want("Alan Turing", "name").
		want("alan@example.com", "email").
		want("ACTIVE", "status")
}

func TestAMissingCustomerIs404(t *testing.T) {
	send(t, customers.NewHandler(customers.NewStore()), "GET", "/customers/424242", "").wantStatus(404)
}
