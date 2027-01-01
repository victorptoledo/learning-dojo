package billing

import (
	"encoding/base64"
	"encoding/json"
	"fmt"
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"time"
)

const (
	defaultLimit = 50
	maxLimit     = 200
)

var currencyPattern = regexp.MustCompile(`^[A-Z]{3}$`)

// invoiceView is the wire format of version 1: money in cents, a calendar day, an instant in UTC.
type invoiceView struct {
	ID          int64     `json:"id"`
	Customer    string    `json:"customer"`
	AmountCents int64     `json:"amountCents"`
	Currency    string    `json:"currency"`
	Status      string    `json:"status"`
	DueDate     Day       `json:"dueDate"`
	IssuedAt    time.Time `json:"issuedAt"`
}

func viewOf(invoice Invoice) invoiceView {
	return invoiceView{
		ID: invoice.ID, Customer: invoice.Customer, AmountCents: invoice.AmountCents, Currency: invoice.Currency,
		Status: invoice.Status, DueDate: invoice.DueDate, IssuedAt: invoice.IssuedAt.UTC(),
	}
}

type newInvoice struct {
	Customer    string `json:"customer"`
	AmountCents int64  `json:"amountCents"`
	Currency    string `json:"currency"`
	DueDate     Day    `json:"dueDate"`
}

type invoicePage struct {
	Data       []invoiceView `json:"data"`
	NextCursor *string       `json:"nextCursor"`
}

// invoiceAPI has the invoices: the v1 contract restored, each tenant's own invoices only, in
// bounded pages.
type invoiceAPI struct {
	store *InvoiceStore
}

func (a invoiceAPI) list(w http.ResponseWriter, r *http.Request) error {
	query := r.URL.Query()
	limit, afterID := defaultLimit, int64(0)
	if query.Has("limit") {
		var err error
		if limit, err = strconv.Atoi(query.Get("limit")); err != nil || limit < 1 || limit > maxLimit {
			detail := fmt.Sprintf("limit must be between 1 and %d", maxLimit)
			return problemError{http.StatusBadRequest, "invalid-parameter", "Invalid parameter", detail}
		}
	}
	if query.Has("cursor") {
		var ok bool
		if afterID, ok = decodeCursor(query.Get("cursor")); !ok {
			detail := "this cursor was not issued by this API; start again without one"
			return problemError{http.StatusBadRequest, "invalid-cursor", "Invalid cursor", detail}
		}
	}
	found := a.store.OfTenantAfter(tenantOf(r), afterID, limit+1)
	page := invoicePage{Data: []invoiceView{}}
	for _, invoice := range found[:min(limit, len(found))] {
		page.Data = append(page.Data, viewOf(invoice))
	}
	if len(found) > limit {
		next := encodeCursor(page.Data[limit-1].ID)
		page.NextCursor = &next
		query.Set("cursor", next)
		w.Header().Set("Link", fmt.Sprintf(`<http://%s%s?%s>; rel="next"`, r.Host, r.URL.Path, query.Encode()))
	}
	return writeJSON(w, http.StatusOK, page)
}

func (a invoiceAPI) get(w http.ResponseWriter, r *http.Request) error {
	invoice, err := ownedInvoice(a.store, tenantOf(r), r.PathValue("id"))
	if err != nil {
		return err
	}
	return writeJSON(w, http.StatusOK, viewOf(invoice))
}

func (a invoiceAPI) create(w http.ResponseWriter, r *http.Request) error {
	var request newInvoice
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		return fmt.Errorf("%w: %w", ErrInvalid, err)
	}
	if strings.TrimSpace(request.Customer) == "" || request.AmountCents <= 0 ||
		!currencyPattern.MatchString(request.Currency) || request.DueDate == "" {
		return fmt.Errorf("%w: send a customer, positive amountCents, a currency and a dueDate", ErrInvalid)
	}
	invoice := a.store.Add(tenantOf(r), request.Customer, request.AmountCents, request.Currency, request.DueDate)
	w.Header().Set("Location", fmt.Sprintf("/invoices/%d", invoice.ID))
	return writeJSON(w, http.StatusCreated, viewOf(invoice))
}

// ownedInvoice returns the tenant's own invoice; another tenant's is as unknown as one that does
// not exist.
func ownedInvoice(store *InvoiceStore, tenant, id string) (Invoice, error) {
	number, err := strconv.ParseInt(id, 10, 64)
	invoice, ok := store.Find(number)
	if err != nil || !ok || invoice.Tenant != tenant {
		return Invoice{}, problemError{http.StatusNotFound, "invoice-not-found", "Invoice not found", "no invoice " + id}
	}
	return invoice, nil
}

func encodeCursor(lastID int64) string {
	return base64.RawURLEncoding.EncodeToString(fmt.Appendf(nil, "v1:%d", lastID))
}

func decodeCursor(cursor string) (lastID int64, ok bool) {
	text, err := base64.RawURLEncoding.DecodeString(cursor)
	if err != nil {
		return 0, false
	}
	digits, ok := strings.CutPrefix(string(text), "v1:")
	if !ok {
		return 0, false
	}
	lastID, err = strconv.ParseInt(digits, 10, 64)
	return lastID, err == nil && lastID >= 0
}
