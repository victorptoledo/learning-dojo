// Package adapters holds the driven adapters of the transfer use case.
package adapters

import (
	"fmt"
	"maps"

	"dojo/bank/domain"
)

// InMemoryBank is a driven adapter: accounts in memory, with transactions that roll back by
// restoring a snapshot. It is both the Accounts and the Transactions port.
type InMemoryBank struct {
	accounts map[string]domain.Account
}

// NewInMemoryBank is an empty bank.
func NewInMemoryBank() *InMemoryBank {
	return &InMemoryBank{accounts: map[string]domain.Account{}}
}

// Open adds an account; an existing id is an error.
func (b *InMemoryBank) Open(account domain.Account) error {
	if _, exists := b.accounts[account.ID]; exists {
		return fmt.Errorf("account exists: %s", account.ID)
	}
	b.accounts[account.ID] = account
	return nil
}

// Find returns the account with id.
func (b *InMemoryBank) Find(id string) (domain.Account, bool) {
	account, ok := b.accounts[id]
	return account, ok
}

// Save replaces a known account.
func (b *InMemoryBank) Save(account domain.Account) error {
	if _, ok := b.accounts[account.ID]; !ok {
		return fmt.Errorf("%w: %s", domain.ErrUnknownAccount, account.ID)
	}
	b.accounts[account.ID] = account
	return nil
}

// InTransaction runs work and restores the accounts as they were if it fails.
func (b *InMemoryBank) InTransaction(work func() error) error {
	snapshot := maps.Clone(b.accounts)
	if err := work(); err != nil {
		b.accounts = snapshot
		return err
	}
	return nil
}
