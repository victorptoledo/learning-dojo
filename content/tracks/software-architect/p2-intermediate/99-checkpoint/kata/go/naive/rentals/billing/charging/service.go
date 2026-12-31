// Package charging provides billing's api over its own ledger.
package charging

import (
	"dojo/rentals/billing"
	"dojo/rentals/billing/ledger"
)

type Service struct {
	ledger ledger.Ledger
}

func NewService() *Service {
	return &Service{}
}

func (s *Service) Charge(request billing.ChargeRequest) billing.ChargeReceipt {
	id := s.ledger.Post(request.CustomerID, request.Reference, request.AmountCents)
	return billing.ChargeReceipt{
		ChargeID: id, CustomerID: request.CustomerID, Reference: request.Reference, AmountCents: request.AmountCents,
	}
}

func (s *Service) Charges() []billing.ChargeReceipt {
	var receipts []billing.ChargeReceipt
	for _, entry := range s.ledger.Entries() {
		receipts = append(receipts, billing.ChargeReceipt{
			ChargeID: entry.ID, CustomerID: entry.CustomerID, Reference: entry.Reference, AmountCents: entry.AmountCents,
		})
	}
	return receipts
}
