package quotes

import (
	"errors"
	"strings"
)

// QuoteRequest is what is being quoted. Build it with NewQuoteRequest and options, so no value
// can land in the wrong slot.
type QuoteRequest struct {
	Customer  string
	Product   string
	Quantity  int
	UnitCents int64
	VIP       bool
	Coupon    string
	Express   bool
}

// Option sets one field of a request: Go's functional options do the builder's job.
type Option func(*QuoteRequest)

// WithQuantity sets the quantity (default 1).
func WithQuantity(quantity int) Option { return func(r *QuoteRequest) { r.Quantity = quantity } }

// WithUnitCents sets the unit price (default 0).
func WithUnitCents(cents int64) Option { return func(r *QuoteRequest) { r.UnitCents = cents } }

// VIP marks the customer as a VIP.
func VIP() Option { return func(r *QuoteRequest) { r.VIP = true } }

// WithCoupon applies a coupon code.
func WithCoupon(code string) Option { return func(r *QuoteRequest) { r.Coupon = code } }

// Express asks for express shipping.
func Express() Option { return func(r *QuoteRequest) { r.Express = true } }

// NewQuoteRequest builds a validated request.
func NewQuoteRequest(customer, product string, options ...Option) (QuoteRequest, error) {
	r := QuoteRequest{Customer: customer, Product: product, Quantity: 1}
	for _, option := range options {
		option(&r)
	}
	switch {
	case strings.TrimSpace(r.Customer) == "":
		return QuoteRequest{}, errors.New("customer is required")
	case strings.TrimSpace(r.Product) == "":
		return QuoteRequest{}, errors.New("product is required")
	case r.Quantity < 1:
		return QuoteRequest{}, errors.New("quantity must be at least 1")
	case r.UnitCents < 0:
		return QuoteRequest{}, errors.New("unit price cannot be negative")
	}
	return r, nil
}
