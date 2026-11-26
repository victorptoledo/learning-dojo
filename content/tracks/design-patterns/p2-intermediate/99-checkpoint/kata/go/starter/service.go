package quotes

import (
	"errors"
	"fmt"
	"strings"
)

// QuoteService prices quotes. Seven positional parameters (two of them booleans that are easy
// to swap), the pricing rules in one method in a fixed order, and the audit log and the sales
// mail called directly at the end: a new rule or a new party interested in quotes means
// editing this type.
type QuoteService struct {
	audit *AuditLog
	mail  *SalesTeamMail
}

// NewQuoteService prices quotes and tells audit and mail.
func NewQuoteService(audit *AuditLog, mail *SalesTeamMail) *QuoteService {
	return &QuoteService{audit: audit, mail: mail}
}

// Quote prices a request.
func (s *QuoteService) Quote(customer, product string, quantity int, unitCents int64, vip bool, coupon string, express bool) (Quote, error) {
	switch {
	case strings.TrimSpace(customer) == "":
		return Quote{}, errors.New("customer is required")
	case strings.TrimSpace(product) == "":
		return Quote{}, errors.New("product is required")
	case quantity < 1:
		return Quote{}, errors.New("quantity must be at least 1")
	case unitCents < 0:
		return Quote{}, errors.New("unit price cannot be negative")
	}
	cents := int64(quantity) * unitCents
	var adjustments []string
	if quantity >= 10 {
		cents -= cents * 5 / 100
		adjustments = append(adjustments, "bulk -5%")
	}
	if vip {
		cents -= cents * 10 / 100
		adjustments = append(adjustments, "vip -10%")
	}
	if coupon == "SAVE5" {
		cents = max(0, cents-500)
		adjustments = append(adjustments, "coupon SAVE5")
	}
	if express {
		cents += 1500
		adjustments = append(adjustments, "express +15.00")
	}
	cents += (cents*23 + 50) / 100
	adjustments = append(adjustments, "tax 23%")

	quote := Quote{Customer: customer, Cents: cents, Adjustments: adjustments}
	s.audit.Record(fmt.Sprintf("%s %s x%d = %d", customer, product, quantity, cents))
	if cents > 100_000 {
		s.mail.Send(fmt.Sprintf("Big quote for %s: %d", customer, cents))
	}
	return quote, nil
}
