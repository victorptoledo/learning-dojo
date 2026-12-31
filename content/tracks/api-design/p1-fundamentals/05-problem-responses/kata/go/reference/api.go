package bank

import (
	"encoding/json"
	"fmt"
	"net/http"
)

// NewHandler serves GET /accounts/{id} and POST /accounts/{id}/withdrawals. Its handlers return
// their errors: writeError decides how they look on the wire.
func NewHandler(bank *Bank) http.Handler {
	api := api{bank}
	mux := http.NewServeMux()
	mux.Handle("GET /accounts/{id}", handler(api.account))
	mux.Handle("POST /accounts/{id}/withdrawals", handler(api.withdraw))
	mux.Handle("/", handler(func(http.ResponseWriter, *http.Request) error { return errNoResource }))
	return mux
}

// handler is a handler that may fail before it writes anything.
type handler func(http.ResponseWriter, *http.Request) error

func (h handler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if err := h(w, r); err != nil {
		writeError(w, r, err)
	}
}

type api struct {
	bank *Bank
}

func (a api) account(w http.ResponseWriter, r *http.Request) error {
	account, err := a.bank.Account(r.PathValue("id"))
	if err != nil {
		return err
	}
	return writeJSON(w, http.StatusOK, account)
}

func (a api) withdraw(w http.ResponseWriter, r *http.Request) error {
	var request WithdrawalRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		return errMalformed
	}
	if err := request.Validate(); err != nil {
		return err
	}
	withdrawal, err := a.bank.Withdraw(r.PathValue("id"), request)
	if err != nil {
		return err
	}
	w.Header().Set("Location", fmt.Sprintf("http://%s%s/%d", r.Host, r.URL.Path, withdrawal.ID))
	return writeJSON(w, http.StatusCreated, withdrawal)
}

func writeJSON(w http.ResponseWriter, status int, body any) error {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(body)
}
