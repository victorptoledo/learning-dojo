package checkout

import (
	"encoding/json"
	"errors"
	"net/http"
	"strings"
)

// readCheckout decodes and checks the body of POST /checkout.
func readCheckout(r *http.Request) (CheckoutRequest, error) {
	var request CheckoutRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		return CheckoutRequest{}, err
	}
	for _, text := range []string{request.CustomerName, request.SKU, request.Address} {
		if strings.TrimSpace(text) == "" {
			return CheckoutRequest{}, errors.New("customerName, sku and address must not be blank")
		}
	}
	if request.Quantity <= 0 || request.TotalCents <= 0 {
		return CheckoutRequest{}, errors.New("quantity and totalCents must be above 0")
	}
	return request, nil
}

func writeJSON(w http.ResponseWriter, status int, value any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(value)
}

// writeProblem answers with a problem detail.
func writeProblem(w http.ResponseWriter, status int, detail string) {
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(map[string]any{"title": http.StatusText(status), "status": status, "detail": detail})
}
