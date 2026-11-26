package quotes

import "fmt"

// QuoteService is the old API, kept for its callers: it builds a request and wires the audit
// log and the sales mail as listeners.
type QuoteService struct {
	engine *QuoteEngine
}

// NewQuoteService prices quotes and tells audit and mail.
func NewQuoteService(audit *AuditLog, mail *SalesTeamMail) *QuoteService {
	engine := NewQuoteEngine(Standard())
	engine.Subscribe(func(r QuoteRequest, q Quote) {
		audit.Record(fmt.Sprintf("%s %s x%d = %d", r.Customer, r.Product, r.Quantity, q.Cents))
	})
	engine.Subscribe(func(r QuoteRequest, q Quote) {
		if q.Cents > 100_000 {
			mail.Send(fmt.Sprintf("Big quote for %s: %d", r.Customer, q.Cents))
		}
	})
	return &QuoteService{engine: engine}
}

// Quote prices a request.
func (s *QuoteService) Quote(customer, product string, quantity int, unitCents int64, vip bool, coupon string, express bool) (Quote, error) {
	options := []Option{WithQuantity(quantity), WithUnitCents(unitCents), WithCoupon(coupon)}
	if vip {
		options = append(options, VIP())
	}
	if express {
		options = append(options, Express())
	}
	request, err := NewQuoteRequest(customer, product, options...)
	if err != nil {
		return Quote{}, err
	}
	return s.engine.Quote(request), nil
}
