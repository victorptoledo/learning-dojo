package billing

// InvoiceRequest is what billing needs to write an invoice, in billing's own words.
type InvoiceRequest struct {
	OrderID, Customer string
	NetCents          int64
}
