package checkout

import (
	"net/http"
)

// NewHandler is the HTTP side of the checkout.
func NewHandler(rollout *Rollout, saga *CheckoutSaga, legacy *LegacyCheckout, orders *Orders) http.Handler {
	mux := http.NewServeMux()
	// TODO: add POST /checkout and GET /orders/{id}.
	return mux
}
