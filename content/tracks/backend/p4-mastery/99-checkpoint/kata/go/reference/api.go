package checkout

import (
	"net/http"
	"strconv"
)

// NewHandler is the HTTP side of the checkout.
func NewHandler(rollout *Rollout, saga *CheckoutSaga, legacy *LegacyCheckout, orders *Orders) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /checkout", func(w http.ResponseWriter, r *http.Request) {
		user := r.Header.Get("X-User")
		if user == "" {
			writeProblem(w, http.StatusBadRequest, "send an X-User")
			return
		}
		request, err := readCheckout(r)
		if err != nil {
			writeProblem(w, http.StatusBadRequest, err.Error())
			return
		}
		var result CheckoutResult
		if rollout.Enabled(SagaCheckout, user) {
			result, err = saga.Start(r.Context(), request)
		} else {
			result = legacy.Checkout(request)
		}
		if err != nil {
			writeProblem(w, http.StatusInternalServerError, "an unexpected error occurred")
			return
		}
		status := http.StatusCreated
		if result.Status != Confirmed {
			status = http.StatusUnprocessableEntity
		}
		writeJSON(w, status, result)
	})
	mux.HandleFunc("GET /orders/{id}", func(w http.ResponseWriter, r *http.Request) {
		id, err := strconv.ParseInt(r.PathValue("id"), 10, 64)
		order, ok := orders.Find(id)
		if err != nil || !ok {
			writeProblem(w, http.StatusNotFound, "order not found")
			return
		}
		customer := order.CustomerName // the backfill has not reached this row yet
		if order.Customer != nil {
			customer = *order.Customer
		}
		writeJSON(w, http.StatusOK, OrderView{order.ID, customer, order.Status, order.Reason})
	})
	return mux
}
