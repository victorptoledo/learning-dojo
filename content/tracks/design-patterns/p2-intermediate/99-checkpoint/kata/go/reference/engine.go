package quotes

import "slices"

// QuoteListener is the observer: told about every quote the engine produces.
type QuoteListener func(request QuoteRequest, quote Quote)

type subscriber struct{ listener QuoteListener }

// QuoteEngine runs the pricing steps in order and tells the listeners. It knows no rule and
// no listener by name.
type QuoteEngine struct {
	steps       []PricingStep
	subscribers []*subscriber
	failed      int
}

// NewQuoteEngine prices with steps, in order.
func NewQuoteEngine(steps []PricingStep) *QuoteEngine {
	return &QuoteEngine{steps: slices.Clone(steps)}
}

// Quote prices request and tells every listener.
func (e *QuoteEngine) Quote(request QuoteRequest) Quote {
	quote := Quote{Customer: request.Customer, Cents: int64(request.Quantity) * request.UnitCents}
	for _, step := range e.steps {
		quote = step(request, quote)
	}
	for _, s := range slices.Clone(e.subscribers) {
		e.notify(s.listener, request, quote)
	}
	return quote
}

// notify calls one listener; a listener that panics is counted and skipped.
func (e *QuoteEngine) notify(listener QuoteListener, request QuoteRequest, quote Quote) {
	defer func() {
		if recover() != nil {
			e.failed++
		}
	}()
	listener(request, quote)
}

// Subscribe adds listener and returns the function that removes it (calling it twice is fine).
func (e *QuoteEngine) Subscribe(listener QuoteListener) (unsubscribe func()) {
	s := &subscriber{listener: listener}
	e.subscribers = append(e.subscribers, s)
	return func() {
		e.subscribers = slices.DeleteFunc(e.subscribers, func(other *subscriber) bool { return other == s })
	}
}

// FailedNotifications counts the listener calls that panicked. A failing listener never
// breaks a quote or the others.
func (e *QuoteEngine) FailedNotifications() int { return e.failed }
