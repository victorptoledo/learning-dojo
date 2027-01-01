package outbox

import (
	"encoding/json"
	"errors"
	"net/http"
	"strings"
)

// readOrder decodes and checks the body of POST /orders.
func readOrder(r *http.Request) (NewOrder, error) {
	var request NewOrder
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		return NewOrder{}, err
	}
	request.Customer = strings.TrimSpace(request.Customer)
	if request.Customer == "" || request.TotalCents <= 0 {
		return NewOrder{}, errors.New("send a customer that is not blank, and a totalCents above 0")
	}
	return request, nil
}

// writeProblem answers with a problem detail.
func writeProblem(w http.ResponseWriter, status int, err error) {
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(map[string]any{
		"title": http.StatusText(status), "status": status, "detail": err.Error(),
	})
}
