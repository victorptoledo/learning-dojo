package quotes

// PricingStep is one link of the pricing pipeline: it returns the quote unchanged or adjusted.
type PricingStep func(request QuoteRequest, quote Quote) Quote

// BulkDiscount takes 5% off from ten items.
func BulkDiscount(request QuoteRequest, quote Quote) Quote {
	if request.Quantity < 10 {
		return quote
	}
	return quote.Adjusted(quote.Cents-quote.Cents*5/100, "bulk -5%")
}

// VIPDiscount takes 10% off for VIPs.
func VIPDiscount(request QuoteRequest, quote Quote) Quote {
	if !request.VIP {
		return quote
	}
	return quote.Adjusted(quote.Cents-quote.Cents*10/100, "vip -10%")
}

// Coupon takes 500 cents off with SAVE5, never below 0.
func Coupon(request QuoteRequest, quote Quote) Quote {
	if request.Coupon != "SAVE5" {
		return quote
	}
	return quote.Adjusted(max(0, quote.Cents-500), "coupon SAVE5")
}

// ExpressShipping adds 1500 cents.
func ExpressShipping(request QuoteRequest, quote Quote) Quote {
	if !request.Express {
		return quote
	}
	return quote.Adjusted(quote.Cents+1500, "express +15.00")
}

// Tax adds 23%, rounded.
func Tax(_ QuoteRequest, quote Quote) Quote {
	return quote.Adjusted(quote.Cents+(quote.Cents*23+50)/100, "tax 23%")
}

// Standard is today's rules, in today's order.
func Standard() []PricingStep {
	return []PricingStep{BulkDiscount, VIPDiscount, Coupon, ExpressShipping, Tax}
}
