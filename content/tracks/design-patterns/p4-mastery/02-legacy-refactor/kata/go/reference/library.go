// Package library is the library's back office: LibraryService coordinates; the rules live in
// MemberType, Loan and the report.
package library

import (
	"errors"
	"fmt"
	"maps"
	"slices"
	"strings"
	"time"
)

const fineLimitCents = 500

// LibraryService keeps books, members, loans, fines and the outbox.
type LibraryService struct {
	books   map[string]Book
	members map[string]Member
	loans   map[string]Loan
	fines   map[string]int64
	outbox  []string
}

// NewLibraryService returns an empty back office.
func NewLibraryService() *LibraryService {
	return &LibraryService{books: map[string]Book{}, members: map[string]Member{}, loans: map[string]Loan{}, fines: map[string]int64{}}
}

// AddBook registers a book.
func (l *LibraryService) AddBook(isbn, title string) error {
	if err := requireText(isbn, "isbn is required"); err != nil {
		return err
	}
	if err := requireText(title, "title is required"); err != nil {
		return err
	}
	if _, ok := l.books[isbn]; ok {
		return fmt.Errorf("book exists: %s", isbn)
	}
	l.books[isbn] = Book{ISBN: isbn, Title: title}
	return nil
}

// AddMember registers a member; the type is parsed by ParseMemberType.
func (l *LibraryService) AddMember(id, memberType string) error {
	if err := requireText(id, "member id is required"); err != nil {
		return err
	}
	parsed, err := ParseMemberType(memberType)
	if err != nil {
		return err
	}
	if _, ok := l.members[id]; ok {
		return fmt.Errorf("member exists: %s", id)
	}
	l.members[id] = Member{ID: id, Type: parsed}
	l.fines[id] = 0
	return nil
}

// Borrow lends a book and returns its due date.
func (l *LibraryService) Borrow(memberID, isbn string, today time.Time) (time.Time, error) {
	member, book, err := l.memberAndBook(memberID, isbn)
	if err == nil {
		err = l.mayBorrow(member, isbn)
	}
	if err != nil {
		return time.Time{}, err
	}
	loan := Loan{Member: member, Book: book, Due: today.AddDate(0, 0, member.Type.LoanDays())}
	l.loans[isbn] = loan
	l.outbox = append(l.outbox, fmt.Sprintf("%s: you borrowed %q, due %s", memberID, book.Title, loan.Due.Format(time.DateOnly)))
	return loan.Due, nil
}

// GiveBack returns a book and the late fee, in cents.
func (l *LibraryService) GiveBack(memberID, isbn string, today time.Time) (int64, error) {
	loan, ok := l.loans[isbn]
	if !ok || loan.Member.ID != memberID {
		return 0, fmt.Errorf("%s has not borrowed %s", memberID, isbn)
	}
	daysLate := loan.DaysLate(today)
	fee := loan.Member.Type.LateFeeCents(daysLate)
	delete(l.loans, isbn)
	l.fines[memberID] += fee
	if fee > 0 {
		l.outbox = append(l.outbox, fmt.Sprintf("%s: %q was %d days late, fee %s", memberID, loan.Book.Title, daysLate, FormatCents(fee)))
	}
	return fee, nil
}

// PayFine pays part or all of a member's fines.
func (l *LibraryService) PayFine(memberID string, cents int64) error {
	owed, err := l.Fines(memberID)
	switch {
	case err != nil:
		return err
	case cents <= 0:
		return errors.New("payment must be positive")
	case cents > owed:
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
	return renderOverdue(slices.Collect(maps.Values(l.loans)), today)
}

// Outbox returns the messages sent so far.
func (l *LibraryService) Outbox() []string { return slices.Clone(l.outbox) }

func (l *LibraryService) memberAndBook(memberID, isbn string) (Member, Book, error) {
	member, ok := l.members[memberID]
	if !ok {
		return Member{}, Book{}, fmt.Errorf("unknown member: %s", memberID)
	}
	book, ok := l.books[isbn]
	if !ok {
		return Member{}, Book{}, fmt.Errorf("unknown book: %s", isbn)
	}
	return member, book, nil
}

func (l *LibraryService) mayBorrow(member Member, isbn string) error {
	_, onLoan := l.loans[isbn]
	switch {
	case onLoan:
		return fmt.Errorf("already on loan: %s", isbn)
	case l.fines[member.ID] > fineLimitCents:
		return fmt.Errorf("unpaid fines: %s", member.ID)
	case l.loansOf(member) >= member.Type.MaxLoans():
		return fmt.Errorf("loan limit reached: %s", member.ID)
	}
	return nil
}

func (l *LibraryService) loansOf(member Member) int {
	count := 0
	for _, loan := range l.loans {
		if loan.Member == member {
			count++
		}
	}
	return count
}

func requireText(text, message string) error {
	if len(strings.TrimSpace(text)) == 0 {
		return errors.New(message)
	}
	return nil
}
