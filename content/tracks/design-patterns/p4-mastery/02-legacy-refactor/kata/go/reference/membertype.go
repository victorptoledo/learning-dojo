package library

import "fmt"

// MemberType replaces the member-type strings: every rule that varies by type lives here.
type MemberType int

// The member types, in this order.
const (
	Student MemberType = iota
	Staff
	Guest
)

type memberRules struct {
	name       string
	maxLoans   int
	loanDays   int
	centsADay  int64
	capInCents int64 // 0: no cap
}

var rules = []memberRules{
	Student: {name: "student", maxLoans: 3, loanDays: 14, centsADay: 10, capInCents: 500},
	Staff:   {name: "staff", maxLoans: 10, loanDays: 28},
	Guest:   {name: "guest", maxLoans: 1, loanDays: 7, centsADay: 50},
}

// MemberTypes lists every member type.
func MemberTypes() []MemberType { return []MemberType{Student, Staff, Guest} }

// ParseMemberType reads the exact lower-case name of a type.
func ParseMemberType(text string) (MemberType, error) {
	for _, t := range MemberTypes() {
		if t.String() == text {
			return t, nil
		}
	}
	return 0, fmt.Errorf("unknown member type: %s", text)
}

func (t MemberType) String() string { return rules[t].name }

// MaxLoans is how many books a member of this type may hold at once.
func (t MemberType) MaxLoans() int { return rules[t].maxLoans }

// LoanDays is how long a member of this type may keep a book.
func (t MemberType) LoanDays() int { return rules[t].loanDays }

// LateFeeCents is the fee for returning a book daysLate days late.
func (t MemberType) LateFeeCents(daysLate int64) int64 {
	fee := daysLate * rules[t].centsADay
	if rules[t].capInCents > 0 {
		return min(rules[t].capInCents, fee)
	}
	return fee
}
