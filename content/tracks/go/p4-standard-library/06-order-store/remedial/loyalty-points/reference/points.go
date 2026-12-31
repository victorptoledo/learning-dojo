// Package points keeps the loyalty points of members in a SQL database.
package points

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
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
	var m Member
	err := s.db.QueryRowContext(ctx, "SELECT id, name, points FROM members WHERE id = $1", id).
		Scan(&m.ID, &m.Name, &m.Points)
	if errors.Is(err, sql.ErrNoRows) {
		return Member{}, fmt.Errorf("get member %d: %w", id, ErrNotFound)
	}
	if err != nil {
		return Member{}, fmt.Errorf("get member %d: %w", id, err)
	}
	return m, nil
}

// Richest returns the members with at least this many points, by id.
func (s *Store) Richest(ctx context.Context, atLeast int64) ([]Member, error) {
	rows, err := s.db.QueryContext(ctx,
		"SELECT id, name, points FROM members WHERE points >= $1 ORDER BY id", atLeast)
	if err != nil {
		return nil, fmt.Errorf("richest members: %w", err)
	}
	defer rows.Close()
	var members []Member
	for rows.Next() {
		var m Member
		if err := rows.Scan(&m.ID, &m.Name, &m.Points); err != nil {
			return nil, fmt.Errorf("richest members: %w", err)
		}
		members = append(members, m)
	}
	// Next also returns false when the connection breaks halfway.
	if err := rows.Err(); err != nil {
		return nil, fmt.Errorf("richest members: %w", err)
	}
	return members, nil
}

// Move takes points from one member and gives them to another, or changes nothing.
func (s *Store) Move(ctx context.Context, from, to, points int64) error {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return fmt.Errorf("move points: %w", err)
	}
	defer tx.Rollback() // does nothing after a Commit
	if err := change(ctx, tx, from, -points); err != nil {
		return err
	}
	if err := change(ctx, tx, to, points); err != nil {
		return err
	}
	if err := tx.Commit(); err != nil {
		return fmt.Errorf("move points: %w", err)
	}
	return nil
}

func change(ctx context.Context, tx *sql.Tx, id, points int64) error {
	result, err := tx.ExecContext(ctx, "UPDATE members SET points = points + $1 WHERE id = $2", points, id)
	if err != nil {
		return fmt.Errorf("change points of member %d: %w", id, err)
	}
	changed, err := result.RowsAffected()
	if err != nil {
		return fmt.Errorf("change points of member %d: %w", id, err)
	}
	if changed == 0 {
		return fmt.Errorf("change points of member %d: %w", id, ErrNotFound)
	}
	return nil
}
