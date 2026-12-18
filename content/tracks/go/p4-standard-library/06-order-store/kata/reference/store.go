// Package store keeps orders in a SQL database through database/sql.
package store

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
	"strings"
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
	s := &Store{db: db, timeout: DefaultTimeout}
	for _, opt := range opts {
		opt(s)
	}
	return s
}

const selectOrders = "SELECT id, customer, status, note FROM orders"

type scanner interface {
	Scan(dest ...any) error
}

func scanOrder(row scanner) (Order, error) {
	var o Order
	var note sql.NullString
	if err := row.Scan(&o.ID, &o.Customer, &o.Status, &note); err != nil {
		return Order{}, err
	}
	o.Note = note.String
	return o, nil
}

// Get returns one order, or an error wrapping ErrNotFound.
func (s *Store) Get(ctx context.Context, id int64) (Order, error) {
	ctx, cancel := context.WithTimeout(ctx, s.timeout)
	defer cancel()
	o, err := scanOrder(s.db.QueryRowContext(ctx, selectOrders+" WHERE id = $1", id))
	if errors.Is(err, sql.ErrNoRows) {
		return Order{}, fmt.Errorf("order %d: %w", id, ErrNotFound)
	}
	if err != nil {
		return Order{}, fmt.Errorf("get order %d: %w", id, err)
	}
	return o, nil
}

// ByStatus returns the orders whose status is one of statuses, by id.
func (s *Store) ByStatus(ctx context.Context, statuses ...string) ([]Order, error) {
	if len(statuses) == 0 {
		return nil, nil
	}
	placeholders := make([]string, len(statuses))
	args := make([]any, len(statuses))
	for i, status := range statuses {
		placeholders[i] = fmt.Sprintf("$%d", i+1)
		args[i] = status
	}
	query := selectOrders + " WHERE status IN (" + strings.Join(placeholders, ", ") + ") ORDER BY id"

	ctx, cancel := context.WithTimeout(ctx, s.timeout)
	defer cancel()
	rows, err := s.db.QueryContext(ctx, query, args...)
	if err != nil {
		return nil, fmt.Errorf("orders by status: %w", err)
	}
	defer rows.Close()
	var orders []Order
	for rows.Next() {
		o, err := scanOrder(rows)
		if err != nil {
			return nil, fmt.Errorf("orders by status: %w", err)
		}
		orders = append(orders, o)
	}
	if err := rows.Err(); err != nil {
		return nil, fmt.Errorf("orders by status: %w", err)
	}
	return orders, nil
}

// Place stores an order and its items in one transaction and returns the new id.
func (s *Store) Place(ctx context.Context, customer, note string, items ...Item) (id int64, err error) {
	if len(items) == 0 {
		return 0, ErrEmptyOrder
	}
	ctx, cancel := context.WithTimeout(ctx, s.timeout)
	defer cancel()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return 0, fmt.Errorf("place order: %w", err)
	}
	defer func() {
		if err != nil {
			_ = tx.Rollback()
		}
	}()

	nullableNote := sql.NullString{String: note, Valid: note != ""}
	err = tx.QueryRowContext(ctx, "INSERT INTO orders (customer, status, note) VALUES ($1, 'new', $2) RETURNING id", customer, nullableNote).Scan(&id)
	if err != nil {
		return 0, fmt.Errorf("place order: %w", err)
	}
	for _, item := range items {
		_, err = tx.ExecContext(ctx, "INSERT INTO order_items (order_id, sku, qty) VALUES ($1, $2, $3)", id, item.SKU, item.Qty)
		if err != nil {
			return 0, fmt.Errorf("place order: item %s: %w", item.SKU, err)
		}
	}
	if err = tx.Commit(); err != nil {
		return 0, fmt.Errorf("place order: %w", err)
	}
	return id, nil
}
