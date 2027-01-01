package statements

import (
	"context"
	"database/sql"
	"strings"
)

var orderBy = map[string]string{
	"bookedOn":  "booked_on",
	"-bookedOn": "booked_on desc",
	"amount":    "amount",
	"-amount":   "amount desc",
}

// escapeLike makes a % or _ typed by the user a character to find, not a wildcard.
var escapeLike = strings.NewReplacer(`\`, `\\`, "%", `\%`, "_", `\_`)

// EntrySearch searches the statement entries of an account.
type EntrySearch struct {
	db *sql.DB
}

// Find returns up to size entries whose description contains q, in the order of sort.
func (s *EntrySearch) Find(ctx context.Context, accountID int64, q, sort string, size int) ([]EntryView, error) {
	order, ok := orderBy[sort]
	if !ok {
		return nil, badRequest("sort must be bookedOn, -bookedOn, amount or -amount")
	}
	if size < 1 || size > 100 {
		return nil, badRequest("size must be from 1 to 100")
	}
	rows, err := s.db.QueryContext(ctx, "select id, booked_on, description, amount from entries"+
		` where account_id = ? and lower(description) like lower(?) escape '\'`+
		" order by "+order+", id limit ?", accountID, "%"+escapeLike.Replace(q)+"%", size)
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
