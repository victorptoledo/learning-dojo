package payments

import (
	"net/http"
)

// NewHandler serves POST /payments.
func NewHandler(payments *PaymentService) http.Handler {
	mux := http.NewServeMux()
	// TODO: add POST /payments.
	return mux
}
