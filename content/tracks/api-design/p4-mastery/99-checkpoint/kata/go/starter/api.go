package billing

import (
	"encoding/json"
	"net/http"
)

// NewHandler serves the billing API. Written for you.
func NewHandler(tenants *Tenants, store *InvoiceStore, gateway *PaymentGateway) http.Handler {
	invoices := invoiceAPI{store}
	payments := newPaymentAPI(store, gateway)
	mux := http.NewServeMux()
	mux.Handle("GET /invoices", handler(invoices.list))
	mux.Handle("POST /invoices", handler(invoices.create))
	mux.Handle("GET /invoices/{id}", handler(invoices.get))
	mux.Handle("POST /invoices/{id}/payments", handler(payments.pay))
	return Authenticated(tenants, mux)
}

// handler is a handler that may fail before it writes anything.
type handler func(http.ResponseWriter, *http.Request) error

func (h handler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if err := h(w, r); err != nil {
		writeError(w, r, err)
	}
}

func writeJSON(w http.ResponseWriter, status int, body any) error {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(body)
}
