// Package points keeps the loyalty points of members in a SQL database.
package points

import (
	"context"
	"database/sql"
	"errors"
)

// ErrNotFound is returned (wrapped) when a member does not exist.
var ErrNotFound = errors.New("member not found")

// Member is one row of the members table.
type Member struct {
	ID     int64
	Name   string
	Points int64
}

// Store reads and changes members.
type Store struct {
	db *sql.DB
}

// New returns a Store over db.
func New(db *sql.DB) *Store {
	return &Store{db: db}
}

// Get returns one member, or an error that wraps ErrNotFound.
func (s *Store) Get(ctx context.Context, id int64) (Member, error) {
	return Member{}, errors.New("todo: write Get")
}

// Richest returns the members with at least this many points, by id.
func (s *Store) Richest(ctx context.Context, atLeast int64) ([]Member, error) {
	return nil, errors.New("todo: write Richest")
}

// Move takes points from one member and gives them to another, or changes nothing.
func (s *Store) Move(ctx context.Context, from, to, points int64) error {
	return errors.New("todo: write Move")
}
