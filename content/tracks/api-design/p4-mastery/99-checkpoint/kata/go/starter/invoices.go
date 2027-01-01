package billing

import (
	"encoding/json"
	"fmt"
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"time"
)

var currencyPattern = regexp.MustCompile(`^[A-Z]{3}$`)

// lisbon is the zone of the office, in summer.
var lisbon = time.FixedZone("WEST", 60*60)

// invoiceView has "friendlier" money and dates for the dashboard (merged without review).
type invoiceView struct {
	ID       int64   `json:"id"`
	Customer string  `json:"customer"`
	Amount   float64 `json:"amount"`
	Currency string  `json:"currency"`
	Status   string  `json:"status"`
	DueDate  string  `json:"dueDate"`
	IssuedAt string  `json:"issuedAt"`
}

func viewOf(invoice Invoice) invoiceView {
	return invoiceView{
		ID: invoice.ID, Customer: invoice.Customer, Amount: float64(invoice.AmountCents) / 100,
		Currency: invoice.Currency, Status: invoice.Status, DueDate: string(invoice.DueDate) + "T00:00:00",
		IssuedAt: invoice.IssuedAt.In(lisbon).Format("2006-01-02T15:04:05"),
	}
}

type newInvoice struct {
	Customer string  `json:"customer"`
	Amount   float64 `json:"amount"`
	Currency string  `json:"currency"`
	DueDate  Day     `json:"dueDate"`
}

// invoiceAPI has the invoices, after last month's "cleanup" refactoring.
type invoiceAPI struct {
	store *InvoiceStore
}

func (a invoiceAPI) list(w http.ResponseWriter, r *http.Request) error {
	data := []invoiceView{}
	for _, invoice := range a.store.OfTenant(tenantOf(r)) {
		data = append(data, viewOf(invoice))
	}
	return writeJSON(w, http.StatusOK, map[string]any{"data": data})
}

func (a invoiceAPI) get(w http.ResponseWriter, r *http.Request) error {
	id, _ := strconv.ParseInt(r.PathValue("id"), 10, 64)
	invoice, ok := a.store.Find(id)
	if !ok {
		http.NotFound(w, r)
		return nil
	}
	return writeJSON(w, http.StatusOK, viewOf(invoice))
}

func (a invoiceAPI) create(w http.ResponseWriter, r *http.Request) error {
	var request newInvoice
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		return fmt.Errorf("%w: %w", ErrInvalid, err)
	}
	if strings.TrimSpace(request.Customer) == "" || request.Amount <= 0 ||
		!currencyPattern.MatchString(request.Currency) || request.DueDate == "" {
		return fmt.Errorf("%w: send a customer, a positive amount, a currency and a dueDate", ErrInvalid)
	}
	cents := int64(request.Amount * 100)
	invoice := a.store.Add(tenantOf(r), request.Customer, cents, request.Currency, request.DueDate)
	w.Header().Set("Location", fmt.Sprintf("/invoices/%d", invoice.ID))
	return writeJSON(w, http.StatusCreated, viewOf(invoice))
}
