// Package store keeps orders in a SQL database through database/sql.
package store

import (
	"context"
	"database/sql"
	"errors"
	"time"
)

// ErrNotFound is returned (wrapped) when an order does not exist.
var ErrNotFound = errors.New("order not found")

// ErrEmptyOrder is returned when Place is called without items.
var ErrEmptyOrder = errors.New("an order needs at least one item")

// DefaultTimeout bounds every call unless WithTimeout says otherwise.
const DefaultTimeout = 2 * time.Second

// Order is one row of the orders table; Note is "" when the column is NULL.
type Order struct {
	ID       int64
	Customer string
	Status   string
	Note     string
}

// Item is one line of an order.
type Item struct {
	SKU string
	Qty int
}

// Store reads and writes orders.
type Store struct {
	db      *sql.DB
	timeout time.Duration
}

// Option configures a Store.
type Option func(*Store)

// WithTimeout sets the time limit of each call.
func WithTimeout(d time.Duration) Option {
	return func(s *Store) { s.timeout = d }
}

// New returns a Store over db, applying the options in order.
func New(db *sql.DB, opts ...Option) *Store {
	return &Store{db: db, timeout: DefaultTimeout}
}

// Get returns one order, or an error wrapping ErrNotFound.
func (s *Store) Get(ctx context.Context, id int64) (Order, error) {
	return Order{}, errors.New("not implemented")
}

// ByStatus returns the orders whose status is one of statuses, by id.
func (s *Store) ByStatus(ctx context.Context, statuses ...string) ([]Order, error) {
	return nil, errors.New("not implemented")
}

// Place stores an order and its items in one transaction and returns the new id.
func (s *Store) Place(ctx context.Context, customer, note string, items ...Item) (int64, error) {
	return 0, errors.New("not implemented")
}
