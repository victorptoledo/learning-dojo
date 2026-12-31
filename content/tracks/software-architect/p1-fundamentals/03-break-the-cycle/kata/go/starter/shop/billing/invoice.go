package billing

// Invoice is an invoice for one order. Do not change it.
type Invoice struct {
	ID, OrderID, Customer string
	NetCents, VATCents    int64
}

func (i Invoice) TotalCents() int64 {
	return i.NetCents + i.VATCents
}
