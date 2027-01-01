package payments

import (
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"strings"
)

// readPayment decodes and checks the body of POST /payments.
func readPayment(r *http.Request) (PaymentRequest, error) {
	var request PaymentRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		return PaymentRequest{}, err
	}
	request.Account = strings.TrimSpace(request.Account)
	if request.Account == "" || request.AmountCents <= 0 {
		return PaymentRequest{}, errors.New("send an account that is not blank, and an amountCents above 0")
	}
	return request, nil
}

// writePayment answers 201 with the payment. Set other headers before calling it.
func writePayment(w http.ResponseWriter, payment Payment) {
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Location", fmt.Sprintf("/payments/%d", payment.ID))
	w.WriteHeader(http.StatusCreated)
	json.NewEncoder(w).Encode(payment)
}

// writeError answers with a problem detail: 402, 409 and 422 for the errors of payments.go, and
// the status otherwise for everything else.
func writeError(w http.ResponseWriter, err error, otherwise int) {
	status := otherwise
	if _, declined := errors.AsType[*DeclinedError](err); declined {
		status = http.StatusPaymentRequired
	} else if errors.Is(err, ErrInProgress) {
		status = http.StatusConflict
	} else if errors.Is(err, ErrKeyReused) {
		status = http.StatusUnprocessableEntity
	}
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(map[string]any{
		"title": http.StatusText(status), "status": status, "detail": err.Error(),
	})
}
