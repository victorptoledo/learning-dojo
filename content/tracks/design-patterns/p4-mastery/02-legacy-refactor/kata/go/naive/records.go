package library

import "time"

// Book is a title on the shelves.
type Book struct {
	ISBN  string
	Title string
}

// Member is someone who may borrow.
type Member struct {
	ID   string
	Type string // still the string it was: MemberType only checks it
}

// Loan is a book a member holds until Due.
type Loan struct {
	Member Member
	Book   Book
	Due    time.Time
}

// DaysLate counts the whole days past Due, or 0.
func (l Loan) DaysLate(today time.Time) int64 {
	return max(0, int64(today.Sub(l.Due).Hours()/24))
}
