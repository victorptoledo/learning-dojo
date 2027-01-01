package billing

import (
	"encoding/json"
	"fmt"
	"net/http"
	"strconv"
	"sync/atomic"
)

type paymentRequest struct {
	AmountCents *int64 `json:"amountCents"`
}

type payment struct {
	ID          string `json:"id"`
	InvoiceID   int64  `json:"invoiceId"`
	AmountCents int64  `json:"amountCents"`
	Currency    string `json:"currency"`
	ChargeID    string `json:"chargeId"`
}

// paymentAPI pays invoices. The mobile app retries this call when the network is slow.
type paymentAPI struct {
	store    *InvoiceStore
	gateway  *PaymentGateway
	payments atomic.Int64
}

func newPaymentAPI(store *InvoiceStore, gateway *PaymentGateway) *paymentAPI {
	return &paymentAPI{store: store, gateway: gateway}
}

func (a *paymentAPI) pay(w http.ResponseWriter, r *http.Request) error {
	id, _ := strconv.ParseInt(r.PathValue("id"), 10, 64)
	invoice, ok := a.store.Find(id)
	if !ok {
		http.NotFound(w, r)
		return nil
	}
	var request paymentRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil || request.AmountCents == nil {
		return fmt.Errorf("%w: send the amountCents", ErrInvalid)
	}
	chargeID, err := a.gateway.Charge(invoice, *request.AmountCents)
	if err != nil {
		return err
	}
	invoice.Status = StatusPaid
	a.store.Save(invoice)
	paid := payment{
		fmt.Sprintf("pay_%d", a.payments.Add(1)), invoice.ID, *request.AmountCents, invoice.Currency, chargeID,
	}
	w.Header().Set("Location", fmt.Sprintf("/invoices/%d/payments/%s", invoice.ID, paid.ID))
	return writeJSON(w, http.StatusCreated, paid)
}
