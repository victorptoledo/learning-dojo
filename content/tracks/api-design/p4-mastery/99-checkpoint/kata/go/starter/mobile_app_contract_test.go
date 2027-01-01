package billing_test

import (
	"fmt"
	"net/http"
	"testing"

	"dojo/billing"
)

// What the mobile app (and every partner integration) relies on: the contract the API had before
// last month's refactoring. It is a consumer contract: every expectation must pass.

func mobileApp() (api http.Handler, store *billing.InvoiceStore, authorization string) {
	tenants, store := billing.NewTenants(), billing.NewInvoiceStore(billing.NewTicker())
	api = billing.NewHandler(tenants, store, &billing.PaymentGateway{})
	return api, store, "Bearer " + tenants.Register("mobile")
}

func TestAnInvoiceHasMoneyInCentsADueDayAndAnIssueInstantInUTC(t *testing.T) {
	api, store, authorization := mobileApp()
	invoice := store.Add("mobile", "Ada Ltd", 12_345, "EUR", "2026-06-30")
	answer := send(t, api, "GET", fmt.Sprintf("/invoices/%d", invoice.ID), "", "Authorization", authorization)
	answer.wantStatus(200).want(map[string]any{
		"id": float64(invoice.ID), "customer": "Ada Ltd", "amountCents": 12345.0, "currency": "EUR",
		"status": "OPEN", "dueDate": "2026-06-30", "issuedAt": "2026-06-01T09:00:00Z",
	})
}

func TestAnInvoiceIsCreatedWithAnAmountInCents(t *testing.T) {
	api, _, authorization := mobileApp()
	body := `{"customer": "Grace Ltd", "amountCents": 1990, "currency": "EUR", "dueDate": "2026-07-01"}`
	answer := send(t, api, "POST", "/invoices", body, "Authorization", authorization)
	answer.wantStatus(201).want(1990, "amountCents").want("2026-07-01", "dueDate")
	if answer.Header().Get("Location") == "" {
		t.Error("there is no Location")
	}
}

func TestTheListWrapsInvoicesInData(t *testing.T) {
	api, store, authorization := mobileApp()
	store.Add("mobile", "Linus Ltd", 500, "EUR", "2026-08-01")
	answer := send(t, api, "GET", "/invoices", "", "Authorization", authorization)
	answer.wantStatus(200).want("Linus Ltd", "data", 0, "customer").want(500, "data", 0, "amountCents")
}
