package payments

import (
	"errors"
)

// PaymentService charges at most once per idempotency key.
type PaymentService struct {
	gateway PaymentGateway
	store   *PaymentStore
}

func NewPaymentService(gateway PaymentGateway, store *PaymentStore) *PaymentService {
	return &PaymentService{gateway, store}
}

// Pay charges, or gives a repeated request the outcome of the first one.
func (s *PaymentService) Pay(key string, request PaymentRequest) (Outcome, error) {
	err := s.store.InsertKey(key, request.Fingerprint())
	if errors.Is(err, ErrDuplicateKey) {
		return s.replay(key, request.Fingerprint())
	}
	if err != nil {
		return Outcome{}, err
	}
	chargeID, err := s.gateway.Charge(request.Account, request.AmountCents)
	if declined, ok := errors.AsType[*DeclinedError](err); ok {
		s.store.FinishDeclined(key, declined)
	}
	if err != nil {
		return Outcome{}, err
	}
	return Outcome{Payment: s.store.FinishPaid(key, request, chargeID)}, nil
}

func (s *PaymentService) replay(key, fingerprint string) (Outcome, error) {
	record, ok := s.store.FindKey(key)
	switch {
	case !ok:
		return Outcome{}, ErrInProgress
	case record.Fingerprint != fingerprint:
		return Outcome{}, ErrKeyReused
	case record.Payment != nil:
		return Outcome{*record.Payment, true}, nil
	case record.Declined != nil:
		return Outcome{}, record.Declined
	}
	return Outcome{}, ErrInProgress
}
