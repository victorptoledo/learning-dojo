package domain

import "fmt"

// Account is a bank account as a value: changes give a new account.
type Account struct {
	ID           string
	Currency     string
	BalanceCents int64
}

// Withdraw is the account after paying cents, or ErrInsufficientFunds.
func (a Account) Withdraw(cents int64) (Account, error) {
	if cents > a.BalanceCents {
		return a, fmt.Errorf("%w in %s", ErrInsufficientFunds, a.ID)
	}
	a.BalanceCents -= cents
	return a, nil
}

// Deposit is the account after receiving cents.
func (a Account) Deposit(cents int64) Account {
	a.BalanceCents += cents
	return a
}

// Transfer is what a completed transfer did.
type Transfer struct {
	From, To      string
	DebitedCents  int64
	CreditedCents int64
	Rate          float64
}
