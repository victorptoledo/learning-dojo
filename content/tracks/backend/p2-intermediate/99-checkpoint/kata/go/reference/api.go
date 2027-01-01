package outbox

import (
	"encoding/json"
	"errors"
	"net/http"
)

// NewHandler serves POST /orders.
func NewHandler(orders *OrderService) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /orders", func(w http.ResponseWriter, r *http.Request) {
		request, err := readOrder(r)
		if err != nil {
			writeProblem(w, http.StatusBadRequest, err)
			return
		}
		order, err := orders.Place(request)
		if errors.Is(err, ErrOrderRefused) {
			writeProblem(w, http.StatusUnprocessableEntity, err)
			return
		}
		if err != nil {
			writeProblem(w, http.StatusInternalServerError, err)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusCreated)
		json.NewEncoder(w).Encode(map[string]int64{"id": order.ID})
	})
	return mux
}
