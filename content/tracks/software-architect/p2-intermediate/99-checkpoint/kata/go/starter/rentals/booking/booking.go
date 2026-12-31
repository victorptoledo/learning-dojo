// Package booking decides whether a customer may rent a car, and at what price.
package booking

// Booking is a confirmed booking. Do not change it.
type Booking struct {
	BookingID, CustomerID, Vehicle string
	Days                           int
	PriceCents                     int64
	ChargeID                       string
}

// RefusedError says that the customer may not make this booking.
type RefusedError struct {
	Reason string
}

func (e *RefusedError) Error() string {
	return e.Reason
}
