// Package shipping is what the shipping module publishes.
package shipping

type Shipment struct {
	OrderID, Carrier string
	CostCents        int64
}

type Shipping interface {
	Shipments() []Shipment
}
