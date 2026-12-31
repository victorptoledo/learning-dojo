package events

// SummaryProjection is a read model of open orders per customer, built from events, each
// applied once.
type SummaryProjection struct {
	applied   map[string]bool
	summaries map[string]CustomerSummary
}

func NewSummaryProjection() *SummaryProjection {
	return &SummaryProjection{applied: map[string]bool{}, summaries: map[string]CustomerSummary{}}
}

func (p *SummaryProjection) Apply(event Event) {
	if p.applied[event.ID] {
		return
	}
	p.applied[event.ID] = true
	summary := p.Summary(event.CustomerID)
	switch event.Type {
	case OrderPlaced:
		summary.OpenOrders++
		summary.OpenAmountCents += event.AmountCents
	case OrderCancelled:
		summary.OpenOrders--
		summary.OpenAmountCents -= event.AmountCents
	}
	p.summaries[event.CustomerID] = summary
}

func (p *SummaryProjection) Summary(customerID string) CustomerSummary {
	if summary, ok := p.summaries[customerID]; ok {
		return summary
	}
	return CustomerSummary{CustomerID: customerID}
}
