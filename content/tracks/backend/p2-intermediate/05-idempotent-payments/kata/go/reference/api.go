package payments

import (
	"errors"
	"net/http"
	"strconv"
	"strings"
)

// NewHandler serves POST /payments.
func NewHandler(payments *PaymentService) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /payments", func(w http.ResponseWriter, r *http.Request) {
		key := strings.TrimSpace(r.Header.Get("Idempotency-Key"))
		if key == "" {
			writeError(w, errors.New("send an Idempotency-Key"), http.StatusBadRequest)
			return
		}
		request, err := readPayment(r)
		if err != nil {
			writeError(w, err, http.StatusBadRequest)
			return
		}
		outcome, err := payments.Pay(key, request)
		if err != nil {
			writeError(w, err, http.StatusInternalServerError)
			return
		}
		w.Header().Set("Idempotent-Replayed", strconv.FormatBool(outcome.Replayed))
		writePayment(w, outcome.Payment)
	})
	return mux
}
