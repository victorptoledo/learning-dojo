package fitness

// Metrics holds the metrics of one component. Do not change it.
type Metrics struct {
	Component                           string
	Afferent, Efferent                  int
	Instability, Abstractness, Distance float64
}

// RatchetResult is what a ratchet run found. Do not change it.
type RatchetResult struct {
	NewViolations, Fixed []string
}

// Passes reports whether the build may go on.
func (r RatchetResult) Passes() bool {
	return len(r.NewViolations) == 0
}
