package statements

import (
	"context"
	"database/sql"
	"fmt"
)

// EntrySearch searches the statement entries of an account.
type EntrySearch struct {
	db *sql.DB
}

// Find returns up to size entries whose description contains q, in the order of sort.
func (s *EntrySearch) Find(ctx context.Context, accountID int64, q, sort string, size int) ([]EntryView, error) {
	// TODO: all of these values come from the client.
	query := fmt.Sprintf("select id, booked_on, description, amount from entries"+
		" where account_id = %d and description like '%%%s%%' order by %s limit %d", accountID, q, sort, size)
	rows, err := s.db.QueryContext(ctx, query)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	entries := []EntryView{}
	for rows.Next() {
		var entry EntryView
		if err := rows.Scan(&entry.ID, &entry.BookedOn, &entry.Description, &entry.Amount); err != nil {
			return nil, err
		}
		entries = append(entries, entry)
	}
	return entries, rows.Err()
}
