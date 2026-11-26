package payments

// MeteredGateway is a decorator: it counts the calls that succeed and the calls that fail,
// and changes nothing else.
type MeteredGateway struct {
	inner     PaymentGateway
	successes int
	failures  int
}

// NewMeteredGateway wraps inner.
func NewMeteredGateway(inner PaymentGateway) *MeteredGateway {
	return &MeteredGateway{inner: inner}
}

// Charge delegates to the inner gateway and counts the outcome.
func (g *MeteredGateway) Charge(payment Payment) (Receipt, error) {
	receipt, err := g.inner.Charge(payment)
	if err != nil {
		g.failures++
	} else {
		g.successes++
	}
	return receipt, err
}

// Successes counts the calls that returned a receipt.
func (g *MeteredGateway) Successes() int { return g.successes }

// Failures counts the calls that returned an error.
func (g *MeteredGateway) Failures() int { return g.failures }
