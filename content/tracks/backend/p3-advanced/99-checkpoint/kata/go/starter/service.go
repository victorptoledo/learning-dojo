package statements

import (
	"context"
)

// AccountService is what a user may do with their accounts.
type AccountService struct {
	store  *Store
	search *EntrySearch
	rates  *ResilientRates
}

func (s *AccountService) Get(user string, id int64) (AccountView, error) {
	panic("todo show the account to its owner")
}

func (s *AccountService) Rename(user string, id int64, update AccountUpdate) (AccountView, error) {
	panic("todo change the nickname, and nothing else")
}

func (s *AccountService) Entries(
	ctx context.Context, user string, id int64, q, sort string, size int,
) ([]EntryView, error) {
	panic("todo search the entries of the account")
}

func (s *AccountService) Balance(ctx context.Context, user string, id int64, currency string) (BalanceView, error) {
	panic("todo convert the balance")
}
