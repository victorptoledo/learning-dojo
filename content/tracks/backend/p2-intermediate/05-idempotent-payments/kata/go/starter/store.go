package payments

import (
	"errors"
	"sync"
)

// KeyRecord is what happened to one key. Neither paid nor declined: the first request is still
// running.
type KeyRecord struct {
	Fingerprint string
	Payment     *Payment
	Declined    *DeclinedError
}

// ErrDuplicateKey is returned for a key that is already there, as with a primary key.
var ErrDuplicateKey = errors.New("the key is already there")

// PaymentStore stands for the database: every method is one short transaction. Written for you.
type PaymentStore struct {
	mu       sync.Mutex
	keys     map[string]KeyRecord
	payments int64
}

func NewPaymentStore() *PaymentStore {
	return &PaymentStore{keys: map[string]KeyRecord{}}
}

// InsertKey inserts a key that is still running, or returns ErrDuplicateKey.
func (s *PaymentStore) InsertKey(key, fingerprint string) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	if _, ok := s.keys[key]; ok {
		return ErrDuplicateKey
	}
	s.keys[key] = KeyRecord{Fingerprint: fingerprint}
	return nil
}

// FindKey returns the record of a key, or false if there is none.
func (s *PaymentStore) FindKey(key string) (KeyRecord, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	record, ok := s.keys[key]
	return record, ok
}

// FinishPaid saves the payment and finishes the key, in one transaction.
func (s *PaymentStore) FinishPaid(key string, request PaymentRequest, chargeID string) Payment {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.payments++
	payment := Payment{s.payments, request.Account, request.AmountCents, chargeID}
	record := s.keys[key]
	record.Payment = &payment
	s.keys[key] = record
	return payment
}

// FinishDeclined finishes the key with the answer of the gateway.
func (s *PaymentStore) FinishDeclined(key string, declined *DeclinedError) {
	s.mu.Lock()
	defer s.mu.Unlock()
	record := s.keys[key]
	record.Declined = declined
	s.keys[key] = record
}
