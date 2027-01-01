package bank

import (
	"encoding/json"
	"net/http"
)

// NewHandler serves GET /accounts/{id} and POST /accounts/{id}/withdrawals.
func NewHandler(bank *Bank) http.Handler {
	// TODO: check the body, answer 201, and make every error a problem detail.
	mux := http.NewServeMux()
	mux.HandleFunc("GET /accounts/{id}", func(w http.ResponseWriter, r *http.Request) {
		account, err := bank.Account(r.PathValue("id"))
		if err != nil {
			writeJSON(w, map[string]string{"error": err.Error()})
			return
		}
		writeJSON(w, account)
	})
	mux.HandleFunc("POST /accounts/{id}/withdrawals", func(w http.ResponseWriter, r *http.Request) {
		var request WithdrawalRequest
		json.NewDecoder(r.Body).Decode(&request)
		withdrawal, err := bank.Withdraw(r.PathValue("id"), request)
		if err != nil {
			writeJSON(w, map[string]string{"error": err.Error()})
			return
		}
		writeJSON(w, withdrawal)
	})
	return mux
}

func writeJSON(w http.ResponseWriter, body any) {
	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(body)
}
