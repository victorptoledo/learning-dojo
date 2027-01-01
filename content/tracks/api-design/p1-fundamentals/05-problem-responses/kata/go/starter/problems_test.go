package bank_test

import (
	"testing"

	"dojo/bank"
)

func TestAnExistingAccountIs200(t *testing.T) {
	send(t, bank.NewHandler(bank.NewBank()), "GET", "/accounts/acc-1", "").wantStatus(200).want("Ada", "owner")
}

func TestAnUnknownAccountIsA404Problem(t *testing.T) {
	send(t, bank.NewHandler(bank.NewBank()), "GET", "/accounts/acc-404", "").
		wantStatus(404).wantHeader("Content-Type", "application/problem+json")
}
