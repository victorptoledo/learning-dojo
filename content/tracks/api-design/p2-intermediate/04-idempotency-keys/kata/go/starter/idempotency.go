package payments

import (
	"time"
)

const (
	keptFor  = 24 * time.Hour
	replayed = "Idempotent-Replayed"
)

// Idempotency makes a non-idempotent operation safe to retry: the first request with a key runs,
// later requests with the same key get the first answer again.
type Idempotency struct {
	ticker *Ticker
}

func NewIdempotency(ticker *Ticker) *Idempotency {
	return &Idempotency{ticker: ticker}
}

// Execute runs action at most once per client and key.
//
// client is who is calling (X-Api-Key), and key the Idempotency-Key header, empty when the client
// sent none. operation is the method and path, such as "POST /payments", and request the body: a
// struct that can be compared with ==.
func (i *Idempotency) Execute(client, key, operation string, request any, action func() (Reply, error)) (Reply, error) {
	panic("todo ")
}
