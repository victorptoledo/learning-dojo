package payments

import (
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"sync/atomic"
)

// NewHandler serves POST /payments and POST /refunds, both run through the idempotency layer.
// Written for you: the work is in idempotency.go.
func NewHandler(gateway *Gateway, ticker *Ticker) http.Handler {
	idempotency := NewIdempotency(ticker)
	var payments atomic.Int64
	mux := http.NewServeMux()
	mux.HandleFunc("POST /payments", once(idempotency, func(request PaymentRequest) (Reply, error) {
		chargeID, err := gateway.Charge(request.Account, request.AmountCents)
		if errors.Is(err, ErrCardDeclined) {
			return problem(http.StatusPaymentRequired, "card-declined", "Card declined", err.Error()), nil
		}
		if err != nil {
			return Reply{}, err
		}
		id := fmt.Sprintf("pay_%d", payments.Add(1))
		return Reply{http.StatusCreated, map[string]string{"Location": "/payments/" + id}, map[string]any{
			"id": id, "account": request.Account, "amountCents": request.AmountCents, "chargeId": chargeID,
		}}, nil
	}))
	mux.HandleFunc("POST /refunds", once(idempotency, func(request RefundRequest) (Reply, error) {
		id, err := gateway.Refund(request.PaymentID, request.AmountCents)
		return Reply{http.StatusCreated, nil, map[string]any{
			"id": id, "paymentId": request.PaymentID, "amountCents": request.AmountCents,
		}}, err
	}))
	return mux
}

// once decodes a request and runs its action through the idempotency layer.
func once[T comparable](idempotency *Idempotency, action func(T) (Reply, error)) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		client, key := r.Header.Get("X-Api-Key"), r.Header.Get("Idempotency-Key")
		var request T
		var reply Reply
		if client == "" {
			reply = problem(http.StatusUnauthorized, "unauthorized", "Unauthorized", "send your X-Api-Key")
		} else if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
			reply = problem(http.StatusBadRequest, "malformed-request", "Malformed request", "the body is not valid JSON")
		} else {
			reply, err = idempotency.Execute(client, key, r.Method+" "+r.URL.Path, request, func() (Reply, error) {
				return action(request)
			})
			if err != nil {
				reply = problemFor(err)
			}
		}
		w.Header().Set("Content-Type", "application/json")
		for name, value := range reply.Headers {
			w.Header().Set(name, value)
		}
		w.WriteHeader(reply.Status)
		json.NewEncoder(w).Encode(reply.Body)
	}
}
