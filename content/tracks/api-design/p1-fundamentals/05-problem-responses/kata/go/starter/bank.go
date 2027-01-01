package bank

import (
	"errors"
	"fmt"
	"strings"
	"sync"
	"unicode/utf8"
)

// Account is a bank account. Balances are in cents.
type Account struct {
	ID           string `json:"id"`
	Owner        string `json:"owner"`
	BalanceCents int64  `json:"balanceCents"`
	Frozen       bool   `json:"frozen"`
}

// Withdrawal is a withdrawal that went through.
type Withdrawal struct {
	ID                int64  `json:"id"`
	AccountID         string `json:"accountId"`
	AmountCents       int64  `json:"amountCents"`
	Reference         string `json:"reference"`
	BalanceAfterCents int64  `json:"balanceAfterCents"`
}

// WithdrawalRequest is what a client sends to withdraw money.
type WithdrawalRequest struct {
	AmountCents int64  `json:"amountCents"`
	Reference   string `json:"reference"`
}

// Validate returns a ValidationError with every field that is missing or wrong, or nil.
func (r WithdrawalRequest) Validate() error {
	var fields []FieldError
	if strings.TrimSpace(r.Reference) == "" || utf8.RuneCountInString(r.Reference) > 140 {
		fields = append(fields, FieldError{"#/reference", "must be a text of 1 to 140 characters"})
	}
	if r.AmountCents <= 0 {
		fields = append(fields, FieldError{"#/amountCents", "must be a whole number above 0"})
	}
	if len(fields) > 0 {
		return ValidationError{fields}
	}
	return nil
}

// FieldError is one wrong field. Pointer is a JSON pointer to it, such as #/amountCents.
type FieldError struct {
	Pointer string `json:"pointer"`
	Detail  string `json:"detail"`
}

// ValidationError is a request with fields that are missing or wrong.
type ValidationError struct{ Fields []FieldError }

func (ValidationError) Error() string { return "invalid request" }

type AccountNotFoundError struct{ ID string }

func (e AccountNotFoundError) Error() string { return "account " + e.ID + " does not exist" }

type AccountFrozenError struct{ ID string }

func (e AccountFrozenError) Error() string { return "account " + e.ID + " is frozen" }

type InsufficientFundsError struct{ BalanceCents, RequestedCents int64 }

func (e InsufficientFundsError) Error() string {
	return fmt.Sprintf("balance %d is less than the %d requested", e.BalanceCents, e.RequestedCents)
}

// Bank is the bank, in memory. Written for you.
type Bank struct {
	mu             sync.Mutex
	accounts       map[string]Account
	nextWithdrawal int64
}

// NewBank returns a bank with acc-1 (Ada, 100.00), acc-2 (Linus, 5.00) and acc-3 (Grace, 20.00,
// frozen).
func NewBank() *Bank {
	return &Bank{nextWithdrawal: 1, accounts: map[string]Account{
		"acc-1": {ID: "acc-1", Owner: "Ada", BalanceCents: 10_000},
		"acc-2": {ID: "acc-2", Owner: "Linus", BalanceCents: 500},
		"acc-3": {ID: "acc-3", Owner: "Grace", BalanceCents: 2_000, Frozen: true},
	}}
}

func (b *Bank) Account(id string) (Account, error) {
	b.mu.Lock()
	defer b.mu.Unlock()
	return b.account(id)
}

func (b *Bank) account(id string) (Account, error) {
	account, ok := b.accounts[id]
	if !ok {
		return Account{}, AccountNotFoundError{id}
	}
	return account, nil
}

func (b *Bank) Withdraw(accountID string, request WithdrawalRequest) (Withdrawal, error) {
	b.mu.Lock()
	defer b.mu.Unlock()
	account, err := b.account(accountID)
	if err != nil {
		return Withdrawal{}, err
	}
	if request.AmountCents == 666 {
		// A bug deep in a dependency: its message is not for clients.
		return Withdrawal{}, errors.New("LedgerClient failed at 10.0.3.7:5432 (user=ledger_rw)")
	}
	if account.Frozen {
		return Withdrawal{}, AccountFrozenError{accountID}
	}
	if account.BalanceCents < request.AmountCents {
		return Withdrawal{}, InsufficientFundsError{account.BalanceCents, request.AmountCents}
	}
	account.BalanceCents -= request.AmountCents
	b.accounts[accountID] = account
	withdrawal := Withdrawal{b.nextWithdrawal, accountID, request.AmountCents, request.Reference, account.BalanceCents}
	b.nextWithdrawal++
	return withdrawal, nil
}
