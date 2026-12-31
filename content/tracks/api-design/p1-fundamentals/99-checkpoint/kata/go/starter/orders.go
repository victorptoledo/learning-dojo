package orders

import (
	"fmt"
	"slices"
	"strings"
	"sync"
	"time"
)

type Status string

const (
	Pending   Status = "PENDING"
	Paid      Status = "PAID"
	Shipped   Status = "SHIPPED"
	Cancelled Status = "CANCELLED"
)

// Statuses are the statuses an order can have.
var Statuses = []Status{Pending, Paid, Shipped, Cancelled}

// Order is an order. Totals are in cents.
type Order struct {
	ID         int64     `json:"id"`
	Customer   string    `json:"customer"`
	Status     Status    `json:"status"`
	TotalCents int64     `json:"totalCents"`
	CreatedAt  time.Time `json:"createdAt"`
}

// OrderRequest is what a client sends to place an order.
type OrderRequest struct {
	Customer   string `json:"customer"`
	TotalCents int64  `json:"totalCents"`
}

// Validate returns a ValidationError with every field that is missing or wrong, or nil.
func (r OrderRequest) Validate() error {
	var fields []FieldError
	if r.TotalCents <= 0 {
		fields = append(fields, FieldError{"#/totalCents", "must be a whole number above 0"})
	}
	if strings.TrimSpace(r.Customer) == "" {
		fields = append(fields, FieldError{"#/customer", "must not be blank"})
	}
	if len(fields) > 0 {
		return ValidationError{fields}
	}
	return nil
}

// FieldError is one wrong field. Pointer is a JSON pointer to it, such as #/customer.
type FieldError struct {
	Pointer string `json:"pointer"`
	Detail  string `json:"detail"`
}

// ValidationError is a request with fields that are missing or wrong.
type ValidationError struct{ Fields []FieldError }

func (ValidationError) Error() string { return "invalid request" }

type NotFoundError struct{ ID int64 }

func (e NotFoundError) Error() string { return fmt.Sprintf("order %d does not exist", e.ID) }

type NotCancellableError struct {
	ID     int64
	Status Status
}

func (e NotCancellableError) Error() string {
	return fmt.Sprintf("order %d is %s and can no longer be cancelled", e.ID, e.Status)
}

// ParameterError is a query parameter with a value the API does not accept.
type ParameterError struct{ Parameter, Message string }

func (e ParameterError) Error() string { return e.Message }

// Store holds the orders, in memory. Written for you.
type Store struct {
	mu     sync.Mutex
	orders []Order // the order with ID n is at n-1
}

// NewStore returns a store with 30 orders (IDs 1 to 30) of customers cust-1 to cust-3, in every
// status, created on 2026-03-01 in a shuffled order.
func NewStore() *Store {
	seedDay := time.Date(2026, time.March, 1, 0, 0, 0, 0, time.UTC)
	store := &Store{}
	for i := range 30 {
		id := i + 1
		store.orders = append(store.orders, Order{
			ID:         int64(id),
			Customer:   fmt.Sprintf("cust-%d", id%3+1),
			Status:     Statuses[id%4],
			TotalCents: int64(1000 + id%5*500),
			CreatedAt:  seedDay.Add(time.Duration(id*11%30) * time.Hour),
		})
	}
	return store
}

// All returns every order, by ID. Filtering, sorting and paging are the API's job.
func (s *Store) All() []Order {
	s.mu.Lock()
	defer s.mu.Unlock()
	return slices.Clone(s.orders)
}

func (s *Store) Find(id int64) (Order, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.find(id)
}

func (s *Store) find(id int64) (Order, error) {
	if id < 1 || id > int64(len(s.orders)) {
		return Order{}, NotFoundError{id}
	}
	return s.orders[id-1], nil
}

func (s *Store) Place(request OrderRequest) Order {
	s.mu.Lock()
	defer s.mu.Unlock()
	order := Order{
		ID: int64(len(s.orders)) + 1, Customer: request.Customer, Status: Pending, TotalCents: request.TotalCents,
		CreatedAt: time.Now().UTC().Truncate(time.Second),
	}
	s.orders = append(s.orders, order)
	return order
}

// Cancel cancels a pending or paid order; cancelling a cancelled order changes nothing.
func (s *Store) Cancel(id int64) (Order, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	order, err := s.find(id)
	if err != nil {
		return Order{}, err
	}
	if order.Status == Shipped {
		return Order{}, NotCancellableError{id, order.Status}
	}
	order.Status = Cancelled
	s.orders[id-1] = order
	return order, nil
}
