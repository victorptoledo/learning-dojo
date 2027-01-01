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
	account, err := s.owned(user, id)
	return viewOf(account), err
}

func (s *AccountService) Rename(user string, id int64, update AccountUpdate) (AccountView, error) {
	if _, err := s.owned(user, id); err != nil {
		return AccountView{}, err
	}
	return viewOf(s.store.RenameAccount(id, update.Nickname)), nil
}

func (s *AccountService) Entries(
	ctx context.Context, user string, id int64, q, sort string, size int,
) ([]EntryView, error) {
	if _, err := s.owned(user, id); err != nil {
		return nil, err
	}
	return s.search.Find(ctx, id, q, sort, size)
}

func (s *AccountService) Balance(ctx context.Context, user string, id int64, currency string) (BalanceView, error) {
	account, err := s.owned(user, id)
	if err != nil {
		return BalanceView{}, err
	}
	quote, err := s.rates.Rate(ctx, account.Currency, currency)
	if err != nil {
		return BalanceView{}, err
	}
	return BalanceView{currency, quote.Rate.Convert(account.BalanceCents), quote.Stale}, nil
}

// owned returns the account if it exists and belongs to the user; the same 404 otherwise (BOLA).
func (s *AccountService) owned(user string, id int64) (Account, error) {
	account, ok := s.store.Account(id)
	if !ok || account.Owner != user {
		return Account{}, errAccountNotFound
	}
	return account, nil
}

func viewOf(account Account) AccountView {
	return AccountView{account.ID, account.Nickname, account.Currency, account.BalanceCents}
}
