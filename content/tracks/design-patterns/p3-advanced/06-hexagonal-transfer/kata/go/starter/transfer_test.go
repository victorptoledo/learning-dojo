// These tests describe the design you are refactoring towards, so they do not compile until
// the ports and adapters exist (see README.md).
package bank_test

import (
	"errors"
	"testing"

	"dojo/bank/adapters"
	"dojo/bank/domain"
	"dojo/bank/legacy"
)

func oneToOne(string, string) (float64, error) { return 1, nil }

func TestMoneyMovesBetweenAccountsInTheSameCurrency(t *testing.T) {
	bank := adapters.NewInMemoryBank()
	_ = bank.Open(domain.Account{ID: "a", Currency: "EUR", BalanceCents: 10_000})
	_ = bank.Open(domain.Account{ID: "b", Currency: "EUR"})
	var log []domain.Transfer
	service := domain.NewTransferService(bank, domain.RatesFunc(oneToOne), bank, domain.LogFunc(func(t domain.Transfer) { log = append(log, t) }))

	if _, err := service.Transfer("a", "b", 2_500); err != nil {
		t.Fatal(err)
	}
	a, _ := bank.Find("a")
	b, _ := bank.Find("b")
	if a.BalanceCents != 7_500 || b.BalanceCents != 2_500 || len(log) != 1 {
		t.Errorf("balances %d and %d, %d logged", a.BalanceCents, b.BalanceCents, len(log))
	}
}

func TestTheLegacyFeedHidesBehindAnAntiCorruptionLayer(t *testing.T) {
	if rate, err := adapters.NewLegacyFxRates(legacy.FxFeed{}).Rate("EUR", "USD"); err != nil || rate != 1.0842 {
		t.Errorf("got %v, %v", rate, err)
	}
}

func TestAFailedTransferChangesNothing(t *testing.T) {
	bank := adapters.NewInMemoryBank()
	_ = bank.Open(domain.Account{ID: "a", Currency: "EUR", BalanceCents: 10_000})
	service := domain.NewTransferService(bank, domain.RatesFunc(oneToOne), bank, domain.LogFunc(func(domain.Transfer) {}))
	if _, err := service.Transfer("a", "nobody", 100); !errors.Is(err, domain.ErrUnknownAccount) {
		t.Errorf("got %v", err)
	}
	if a, _ := bank.Find("a"); a.BalanceCents != 10_000 {
		t.Errorf("balance %d", a.BalanceCents)
	}
}
