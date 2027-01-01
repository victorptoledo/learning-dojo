package booking

import (
	"fmt"

	"dojo/rentals/billing"
)

// Service takes bookings, in booking's own language.
type Service struct {
	customers Directory
	billing   billing.Billing
}

func NewService(customers Directory, charges billing.Billing) *Service {
	return &Service{customers: customers, billing: charges}
}

func (s *Service) Book(bookingID, customerID, vehicle string, days int, dailyRateCents int64) (Booking, error) {
	if days < 1 {
		return Booking{}, fmt.Errorf("bad number of days %d", days)
	}
	customer, err := s.customers.Find(customerID)
	if err != nil {
		return Booking{}, fmt.Errorf("customer %s: %w", customerID, err)
	}
	if customer.Standing != Good {
		return Booking{}, &RefusedError{Reason: "customer is " + string(customer.Standing)}
	}
	price := int64(days) * dailyRateCents
	if customer.Business {
		price = price * 9 / 10
	}
	if price > customer.CreditLimitCents {
		return Booking{}, &RefusedError{Reason: "over credit limit"}
	}
	receipt := s.billing.Charge(billing.ChargeRequest{CustomerID: customerID, Reference: bookingID, AmountCents: price})
	return Booking{
		BookingID: bookingID, CustomerID: customerID, Vehicle: vehicle, Days: days, PriceCents: price,
		ChargeID: receipt.ChargeID,
	}, nil
}
