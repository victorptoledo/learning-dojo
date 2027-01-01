package billing

import (
	"encoding/json"
	"fmt"
	"net/http"
	"strconv"
	"strings"
	"sync"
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

type idempotencyKey struct{ tenant, key string }

// paymentAPI pays invoices, safe to retry: one charge per invoice, whatever the network does.
type paymentAPI struct {
	store   *InvoiceStore
	gateway *PaymentGateway

	// mu is held for a whole payment: one runs at a time.
	mu    sync.Mutex
	byKey map[idempotencyKey]payment
}

func newPaymentAPI(store *InvoiceStore, gateway *PaymentGateway) *paymentAPI {
	return &paymentAPI{store: store, gateway: gateway, byKey: map[idempotencyKey]payment{}}
}

func (a *paymentAPI) pay(w http.ResponseWriter, r *http.Request) error {
	key := idempotencyKey{tenantOf(r), r.Header.Get("Idempotency-Key")}
	if strings.TrimSpace(key.key) == "" {
		detail := "payments need an Idempotency-Key header, so that a retry cannot charge twice"
		return problemError{http.StatusBadRequest, "idempotency-key-missing", "Idempotency key missing", detail}
	}
	var request paymentRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil || request.AmountCents == nil {
		return fmt.Errorf("%w: send the amountCents", ErrInvalid)
	}
	paid, replayed, err := a.payOnce(key, r.PathValue("id"), *request.AmountCents)
	if err != nil {
		return err
	}
	if replayed {
		w.Header().Set("Idempotent-Replayed", "true")
	}
	w.Header().Set("Location", fmt.Sprintf("/invoices/%d/payments/%s", paid.InvoiceID, paid.ID))
	return writeJSON(w, http.StatusCreated, paid)
}

func (a *paymentAPI) payOnce(key idempotencyKey, invoiceID string, amountCents int64) (p payment, replayed bool, err error) {
	a.mu.Lock()
	defer a.mu.Unlock()
	if known, ok := a.byKey[key]; ok {
		if strconv.FormatInt(known.InvoiceID, 10) != invoiceID || known.AmountCents != amountCents {
			detail := "this Idempotency-Key was already used for a different payment"
			return payment{}, false, problemError{
				http.StatusUnprocessableEntity, "idempotency-key-reused", "Idempotency key reused", detail,
			}
		}
		return known, true, nil
	}
	invoice, err := ownedInvoice(a.store, key.tenant, invoiceID)
	if err != nil {
		return payment{}, false, err
	}
	paid, err := a.charge(invoice, amountCents)
	if err != nil {
		return payment{}, false, err // the key stays free
	}
	a.byKey[key] = paid
	return paid, false, nil
}

func (a *paymentAPI) charge(invoice Invoice, amountCents int64) (payment, error) {
	if invoice.Status == StatusPaid {
		detail := fmt.Sprintf("invoice %d is already paid", invoice.ID)
		return payment{}, problemError{http.StatusConflict, "invoice-already-paid", "Invoice already paid", detail}
	}
	if amountCents != invoice.AmountCents {
		detail := fmt.Sprintf("the payment must be for the invoice's amount, %d cents", invoice.AmountCents)
		return payment{}, problemError{http.StatusUnprocessableEntity, "amount-mismatch", "Amount mismatch", detail}
	}
	chargeID, err := a.gateway.Charge(invoice, amountCents)
	if err != nil {
		return payment{}, err
	}
	invoice.Status = StatusPaid
	a.store.Save(invoice)
	id := fmt.Sprintf("pay_%d", len(a.byKey)+1)
	return payment{id, invoice.ID, amountCents, invoice.Currency, chargeID}, nil
}
