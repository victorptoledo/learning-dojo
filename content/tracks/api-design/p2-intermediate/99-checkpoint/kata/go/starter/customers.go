package customers

import (
	"errors"
	"regexp"
	"strconv"
	"sync"
)

// Status is the status of a customer. Suspended is new: clients of the first API version only know
// ACTIVE and INACTIVE.
type Status string

const (
	Active    Status = "ACTIVE"
	Inactive  Status = "INACTIVE"
	Suspended Status = "SUSPENDED"
)

// Customer is the customer as the business models it now: split names, several emails (the first is
// the primary one), a status that can also be SUSPENDED, and a country (ISO 3166 alpha-2, or empty
// when unknown). The version goes up on every change.
type Customer struct {
	ID          int64
	GivenName   string
	FamilyName  string
	Emails      []string
	PhoneNumber *string // nil when unknown
	Status      Status
	Country     string
	Version     int64
}

var (
	// ErrNotFound is a customer that does not exist.
	ErrNotFound = errors.New("the customer does not exist")
	// ErrInvalid is a request with a field that is missing or wrong. Wrap it to say which.
	ErrInvalid = errors.New("invalid request")
)

var address = regexp.MustCompile(`^[^@\s]+@[^@\s]+\.[^@\s]+$`)

func IsEmail(text string) bool { return address.MatchString(text) }

// Store holds the customers, in memory. Written for you.
type Store struct {
	mu        sync.Mutex
	customers []Customer // the customer with ID n is at n-1
}

// NewStore returns a store with the customers 1 to 3.
func NewStore() *Store {
	store := &Store{}
	store.Create(Customer{
		GivenName: "Ada", FamilyName: "Lovelace", Emails: []string{"ada@example.com"},
		PhoneNumber: new("+44 20 7946 0001"), Status: Active, Country: "GB",
	})
	store.Create(Customer{
		GivenName: "Linus", FamilyName: "Torvalds", Emails: []string{"linus@example.org", "lt@example.com"},
		PhoneNumber: new("+358 9 0000 0002"), Status: Inactive, Country: "FI",
	})
	store.Create(Customer{
		GivenName: "Grace", FamilyName: "Hopper", Emails: []string{"grace@example.mil"},
		Status: Suspended, Country: "US",
	})
	return store
}

// Get returns a customer by the text of its ID, as it is in the path.
func (s *Store) Get(id string) (Customer, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	number, err := strconv.Atoi(id)
	if err != nil || number < 1 || number > len(s.customers) {
		return Customer{}, ErrNotFound
	}
	return s.customers[number-1], nil
}

// Create adds a customer and returns it with its ID and version 1.
func (s *Store) Create(customer Customer) Customer {
	s.mu.Lock()
	defer s.mu.Unlock()
	customer.ID, customer.Version = int64(len(s.customers))+1, 1
	s.customers = append(s.customers, customer)
	return customer
}
