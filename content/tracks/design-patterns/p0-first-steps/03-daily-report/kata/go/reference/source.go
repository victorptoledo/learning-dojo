package report

// SaleSource is where sales come from.
type SaleSource interface {
	SalesOn(day Day) []Sale
}

// SaleSourceFunc lets a plain function be a SaleSource, as http.HandlerFunc does for
// handlers: tests pass a function literal.
type SaleSourceFunc func(day Day) []Sale

// SalesOn calls f.
func (f SaleSourceFunc) SalesOn(day Day) []Sale {
	return f(day)
}
