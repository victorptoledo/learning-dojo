// Package library is the library's whole back office in one type, grown over eight years. It
// works, and the characterisation tests prove it. Your job is to make it changeable without
// changing what it does. See README.md for the rules.
package library

import (
	"errors"
	"fmt"
	"sort"
	"strings"
	"time"
)

// LibraryService keeps books, members, loans, fines and the outbox.
type LibraryService struct {
	// isbn -> {title, "in" or "out"}
	books map[string][2]string
	// member id -> "student", "staff" or "guest"
	members map[string]string
	// isbn -> {member id, due date}
	loans map[string][]any
	// member id -> unpaid fines in cents
	fines  map[string]int64
	outbox []string
}

// NewLibraryService returns an empty back office.
func NewLibraryService() *LibraryService {
	return &LibraryService{books: map[string][2]string{}, members: map[string]string{}, loans: map[string][]any{}, fines: map[string]int64{}}
}

// AddBook registers a book.
func (l *LibraryService) AddBook(isbn, title string) error {
	if strings.TrimSpace(isbn) == "" {
		return errors.New("isbn is required")
	}
	if strings.TrimSpace(title) == "" {
		return errors.New("title is required")
	}
	if _, ok := l.books[isbn]; ok {
		return fmt.Errorf("book exists: %s", isbn)
	}
	l.books[isbn] = [2]string{title, "in"}
	return nil
}

// AddMember registers a member of type "student", "staff" or "guest".
func (l *LibraryService) AddMember(id, memberType string) error {
	if strings.TrimSpace(id) == "" {
		return errors.New("member id is required")
	}
	if memberType != "student" && memberType != "staff" && memberType != "guest" {
		return fmt.Errorf("unknown member type: %s", memberType)
	}
	if _, ok := l.members[id]; ok {
		return fmt.Errorf("member exists: %s", id)
	}
	l.members[id] = memberType
	l.fines[id] = 0
	return nil
}

// Borrow lends a book and returns its due date.
func (l *LibraryService) Borrow(memberID, isbn string, today time.Time) (time.Time, error) {
	memberType, ok := l.members[memberID]
	if !ok {
		return time.Time{}, fmt.Errorf("unknown member: %s", memberID)
	}
	book, ok := l.books[isbn]
	if !ok {
		return time.Time{}, fmt.Errorf("unknown book: %s", isbn)
	}
	if book[1] == "out" {
		return time.Time{}, fmt.Errorf("already on loan: %s", isbn)
	}
	if l.fines[memberID] > 500 {
		return time.Time{}, fmt.Errorf("unpaid fines: %s", memberID)
	}
	count := 0
	for _, loan := range l.loans {
		if loan[0].(string) == memberID {
			count++
		}
	}
	limit := 1
	if memberType == "student" {
		limit = 3
	} else if memberType == "staff" {
		limit = 10
	}
	if count >= limit {
		return time.Time{}, fmt.Errorf("loan limit reached: %s", memberID)
	}
	days := 7
	if memberType == "student" {
		days = 14
	} else if memberType == "staff" {
		days = 28
	}
	due := today.AddDate(0, 0, days)
	book[1] = "out"
	l.books[isbn] = book
	l.loans[isbn] = []any{memberID, due}
	l.outbox = append(l.outbox, fmt.Sprintf("%s: you borrowed %q, due %s", memberID, book[0], due.Format(time.DateOnly)))
	return due, nil
}

// GiveBack returns a book and the late fee, in cents.
func (l *LibraryService) GiveBack(memberID, isbn string, today time.Time) (int64, error) {
	loan, ok := l.loans[isbn]
	if !ok || loan[0].(string) != memberID {
		return 0, fmt.Errorf("%s has not borrowed %s", memberID, isbn)
	}
	due := loan[1].(time.Time)
	daysLate := max(0, int64(today.Sub(due).Hours()/24))
	var fee int64
	switch l.members[memberID] {
	case "student":
		fee = min(500, daysLate*10)
	case "staff":
		fee = 0
	default:
		fee = daysLate * 50
	}
	delete(l.loans, isbn)
	book := l.books[isbn]
	book[1] = "in"
	l.books[isbn] = book
	l.fines[memberID] += fee
	if fee > 0 {
		l.outbox = append(l.outbox, fmt.Sprintf("%s: %q was %d days late, fee %d.%02d", memberID, book[0], daysLate, fee/100, fee%100))
	}
	return fee, nil
}

// PayFine pays part or all of a member's fines.
func (l *LibraryService) PayFine(memberID string, cents int64) error {
	if _, ok := l.members[memberID]; !ok {
		return fmt.Errorf("unknown member: %s", memberID)
	}
	if cents <= 0 {
		return errors.New("payment must be positive")
	}
	owed := l.fines[memberID]
	if cents > owed {
		return fmt.Errorf("payment exceeds fines: %d", owed)
	}
	l.fines[memberID] = owed - cents
	return nil
}

// Fines returns a member's unpaid fines, in cents.
func (l *LibraryService) Fines(memberID string) (int64, error) {
	if _, ok := l.members[memberID]; !ok {
		return 0, fmt.Errorf("unknown member: %s", memberID)
	}
	return l.fines[memberID], nil
}

// OverdueReport lists the late loans, by member then isbn.
func (l *LibraryService) OverdueReport(today time.Time) string {
	lines := map[string]string{}
	for isbn, loan := range l.loans {
		due := loan[1].(time.Time)
		if due.Before(today) {
			days := int(today.Sub(due).Hours() / 24)
			memberID := loan[0].(string)
			lines[memberID+"|"+isbn] = fmt.Sprintf("%s %s (%d days)", memberID, l.books[isbn][0], days)
		}
	}
	if len(lines) == 0 {
		return "Nothing overdue"
	}
	keys := make([]string, 0, len(lines))
	for key := range lines {
		keys = append(keys, key)
	}
	sort.Strings(keys)
	out := "Overdue on " + today.Format(time.DateOnly) + ":"
	for _, key := range keys {
		out += "\n- " + lines[key]
	}
	return out
}

// Outbox returns the messages sent so far.
func (l *LibraryService) Outbox() []string {
	return append([]string(nil), l.outbox...)
}
