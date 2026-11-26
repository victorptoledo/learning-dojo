package domain

// Account is a bank account. Anyone can change its balance at any time.
type Account struct {
	ID           string
	Currency     string
	BalanceCents int64
}

// Accounts is every account, in a global map that every function reads and writes directly.
var Accounts = map[string]*Account{}
