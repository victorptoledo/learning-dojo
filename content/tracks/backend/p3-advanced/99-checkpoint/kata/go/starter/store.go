package statements

import (
	"database/sql"
	"sync"
)

// Store is the storage that every instance of the API shares. The accounts and the last rates have
// methods; the entries are read with SQL.
type Store struct {
	// DB has one table: entries (id, account_id, booked_on, description, amount). See minisql.go for
	// the SQL that it knows.
	DB *sql.DB

	mu       sync.Mutex
	accounts map[int64]Account
	rates    map[string]Rate
	entries  *entriesTable
}

func NewStore() *Store {
	entries := &entriesTable{}
	return &Store{
		DB:       sql.OpenDB(entries),
		accounts: map[int64]Account{},
		rates:    map[string]Rate{},
		entries:  entries,
	}
}

// AddAccount returns the id of the new account.
func (s *Store) AddAccount(account Account) int64 {
	s.mu.Lock()
	defer s.mu.Unlock()
	account.ID = int64(len(s.accounts) + 1)
	s.accounts[account.ID] = account
	return account.ID
}

func (s *Store) Account(id int64) (Account, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	account, ok := s.accounts[id]
	return account, ok
}

// RenameAccount returns the account with its new nickname.
func (s *Store) RenameAccount(id int64, nickname string) Account {
	s.mu.Lock()
	defer s.mu.Unlock()
	account := s.accounts[id]
	account.Nickname = nickname
	s.accounts[id] = account
	return account
}

func (s *Store) AddEntry(accountID int64, bookedOn, description string, amount int64) {
	s.entries.add(accountID, bookedOn, description, amount)
}

// SaveRate keeps the last rate of a pair such as "USD:EUR".
func (s *Store) SaveRate(pair string, rate Rate) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.rates[pair] = rate
}

func (s *Store) LastRate(pair string) (Rate, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	rate, ok := s.rates[pair]
	return rate, ok
}
