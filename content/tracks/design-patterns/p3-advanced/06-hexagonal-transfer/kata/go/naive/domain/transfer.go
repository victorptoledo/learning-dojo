package domain

import (
	"fmt"
	"math"

	"dojo/bank/legacy"
)

// TransferService is the application service: the use case "transfer money", in terms of its
// ports only.
type TransferService struct {
	accounts     Accounts
	rates        ExchangeRates
	transactions Transactions
	log          TransferLog
}

// NewTransferService builds the use case on its four ports.
func NewTransferService(accounts Accounts, rates ExchangeRates, transactions Transactions, log TransferLog) *TransferService {
	return &TransferService{accounts: accounts, rates: rates, transactions: transactions, log: log}
}

// NewTransferServiceForFeed is naive: a handy constructor that reaches the legacy feed from the
// domain. The structure tests must catch it.
func NewTransferServiceForFeed(accounts Accounts, transactions Transactions, log TransferLog, feed legacy.FxFeed) *TransferService {
	rates := RatesFunc(func(from, to string) (float64, error) {
		answer := feed.Quote(from + to)
		if answer == "N/A" {
			return 0, ErrRateUnavailable
		}
		return 1, nil
	})
	return NewTransferService(accounts, rates, transactions, log)
}

// Transfer moves cents from one account to another, converting the currency, all or nothing.
func (s *TransferService) Transfer(fromID, toID string, cents int64) (Transfer, error) {
	if cents <= 0 {
		return Transfer{}, fmt.Errorf("%w: the amount must be positive", ErrInvalidTransfer)
	}
	if fromID == toID {
		return Transfer{}, fmt.Errorf("%w: cannot transfer to the same account", ErrInvalidTransfer)
	}
	var transfer Transfer
	err := s.transactions.InTransaction(func() error {
		from, err := s.load(fromID)
		if err != nil {
			return err
		}
		to, err := s.load(toID)
		if err != nil {
			return err
		}
		rate := 1.0
		if from.Currency != to.Currency {
			if rate, err = s.rates.Rate(from.Currency, to.Currency); err != nil {
				return err
			}
		}
		credited := int64(math.RoundToEven(rate * float64(cents)))
		withdrawn, err := from.Withdraw(cents)
		if err != nil {
			return err
		}
		if err := s.accounts.Save(withdrawn); err != nil {
			return err
		}
		if err := s.accounts.Save(to.Deposit(credited)); err != nil {
			return err
		}
		transfer = Transfer{From: fromID, To: toID, DebitedCents: cents, CreditedCents: credited, Rate: rate}
		return nil
	})
	if err != nil {
		return Transfer{}, err
	}
	s.log.Record(transfer)
	return transfer, nil
}

func (s *TransferService) load(id string) (Account, error) {
	account, ok := s.accounts.Find(id)
	if !ok {
		return Account{}, fmt.Errorf("%w: %s", ErrUnknownAccount, id)
	}
	return account, nil
}
