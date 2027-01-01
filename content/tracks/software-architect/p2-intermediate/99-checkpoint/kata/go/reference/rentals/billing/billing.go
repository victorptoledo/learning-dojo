// Package billing is what billing publishes for other contexts.
package billing

// ChargeRequest asks for a charge. Do not change it.
type ChargeRequest struct {
	CustomerID, Reference string
	AmountCents           int64
}

// ChargeReceipt confirms a charge. Do not change it.
type ChargeReceipt struct {
	ChargeID, CustomerID, Reference string
	AmountCents                     int64
}

type Billing interface {
	Charge(ChargeRequest) ChargeReceipt
	Charges() []ChargeReceipt
}
