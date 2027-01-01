package billing

import (
	"fmt"
	"math"
	"sync"
	"time"
)

// The billing domain. Written for you.

const (
	StatusOpen = "OPEN"
	StatusPaid = "PAID"
)

// Invoice is an invoice, as the domain keeps it: money in minor units (cents) with its currency, a
// due date and the instant it was issued.
type Invoice struct {
	ID          int64
	Tenant      string
	Customer    string
	AmountCents int64
	Currency    string
	DueDate     Day
	IssuedAt    time.Time
	Status      string
}

// Day is a calendar day, such as "2026-06-30": no time, and no zone. In JSON it is a string, and a
// day that does not exist is an error.
type Day string

func (d *Day) UnmarshalText(text []byte) error {
	if _, err := time.Parse(time.DateOnly, string(text)); err != nil {
		return err
	}
	*d = Day(text)
	return nil
}

// InvoiceStore has the invoices of every tenant, ordered by ID. IDs grow, so new invoices always
// come after the ones that exist. The seeded tenant northwind has 5,000 invoices.
type InvoiceStore struct {
	ticker   *Ticker
	mu       sync.Mutex
	invoices []Invoice
}

func NewInvoiceStore(ticker *Ticker) *InvoiceStore {
	s := &InvoiceStore{ticker: ticker}
	for i := range int64(5000) {
		s.Add("northwind", fmt.Sprintf("Customer %d", i+1), 1001+i, "EUR", "2026-06-30")
	}
	s.Add("contoso", "Fabrikam", 99_00, "USD", "2026-07-15")
	return s
}

// Add stores a new open invoice issued now.
func (s *InvoiceStore) Add(tenant, customer string, amountCents int64, currency string, dueDate Day) Invoice {
	s.mu.Lock()
	defer s.mu.Unlock()
	id := int64(len(s.invoices)) + 1
	invoice := Invoice{id, tenant, customer, amountCents, currency, dueDate, s.ticker.Now(), StatusOpen}
	s.invoices = append(s.invoices, invoice)
	return invoice
}

// Find returns any tenant's invoice with this ID.
func (s *InvoiceStore) Find(id int64) (invoice Invoice, ok bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if id < 1 || id > int64(len(s.invoices)) {
		return Invoice{}, false
	}
	return s.invoices[id-1], true
}

// OfTenant returns every invoice of the tenant, by ID.
func (s *InvoiceStore) OfTenant(tenant string) []Invoice {
	return s.OfTenantAfter(tenant, 0, math.MaxInt)
}

// OfTenantAfter returns at most limit invoices of the tenant whose ID is greater than afterID, by ID.
func (s *InvoiceStore) OfTenantAfter(tenant string, afterID int64, limit int) []Invoice {
	s.mu.Lock()
	defer s.mu.Unlock()
	var found []Invoice
	for _, invoice := range s.invoices[min(afterID, int64(len(s.invoices))):] {
		if len(found) == limit {
			break
		}
		if invoice.Tenant == tenant {
			found = append(found, invoice)
		}
	}
	return found
}

func (s *InvoiceStore) Save(invoice Invoice) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.invoices[invoice.ID-1] = invoice
}

// Ticker is the clock, which the tests can move forward. It tells the time in UTC.
type Ticker struct {
	mu  sync.Mutex
	now time.Time
}

func NewTicker() *Ticker {
	return &Ticker{now: time.Date(2026, time.June, 1, 9, 0, 0, 0, time.UTC)}
}

func (t *Ticker) Now() time.Time {
	t.mu.Lock()
	defer t.mu.Unlock()
	return t.now
}

func (t *Ticker) Advance(duration time.Duration) {
	t.mu.Lock()
	defer t.mu.Unlock()
	t.now = t.now.Add(duration)
}
