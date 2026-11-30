package bank

// app.go is the composition root: the only file that knows both the domain and the adapters.

import (
	"dojo/bank/adapters"
	"dojo/bank/domain"
	"dojo/bank/legacy"
)

// TransferService wires the real adapters.
func TransferService(bank *adapters.InMemoryBank, feed legacy.FxFeed) *domain.TransferService {
	return domain.NewTransferService(bank, adapters.NewLegacyFxRates(feed), bank, adapters.ConsoleTransferLog{})
}
