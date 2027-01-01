package events

// SummaryProjection is a read model of open orders per customer, built from events, each
// applied once.
type SummaryProjection struct {
	// TODO: the ids already applied, and the summaries
}

func NewSummaryProjection() *SummaryProjection {
	return &SummaryProjection{}
}

func (p *SummaryProjection) Apply(event Event) {
	panic("todo apply the event once")
}

func (p *SummaryProjection) Summary(customerID string) CustomerSummary {
	panic("todo read the summary")
}
