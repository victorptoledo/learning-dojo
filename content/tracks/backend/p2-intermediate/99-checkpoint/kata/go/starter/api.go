package outbox

import (
	"net/http"
)

// NewHandler serves POST /orders.
func NewHandler(orders *OrderService) http.Handler {
	mux := http.NewServeMux()
	// TODO: add POST /orders.
	return mux
}
