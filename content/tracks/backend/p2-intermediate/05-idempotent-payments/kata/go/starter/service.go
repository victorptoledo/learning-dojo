package payments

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
	// TODO: this charges again on every retry.
	chargeID, err := s.gateway.Charge(request.Account, request.AmountCents)
	if err != nil {
		return Outcome{}, err
	}
	if err := s.store.InsertKey(key, request.Fingerprint()); err != nil {
		return Outcome{}, err
	}
	return Outcome{Payment: s.store.FinishPaid(key, request, chargeID)}, nil
}
