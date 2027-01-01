package booking

import (
	"fmt"
	"strconv"

	"dojo/legacy/crm"
	"dojo/rentals/billing/ledger"
)

// Service takes bookings. It speaks the CRM's language and writes into billing's ledger.
type Service struct {
	client *crm.Client
	ledger *ledger.Ledger
}

func NewService(client *crm.Client, book *ledger.Ledger) *Service {
	return &Service{client: client, ledger: book}
}

func (s *Service) Book(bookingID, customerID, vehicle string, days int, dailyRateCents int64) (Booking, error) {
	if days < 1 {
		return Booking{}, fmt.Errorf("bad number of days %d", days)
	}
	record, ok := s.client.FetchCustomer(customerID)
	if !ok {
		return Booking{}, fmt.Errorf("unknown customer %s", customerID)
	}
	switch record["STAT_CD"] {
	case "S":
		return Booking{}, &RefusedError{Reason: "customer is suspended"}
	case "X":
		return Booking{}, &RefusedError{Reason: "customer is closed"}
	}
	price := int64(days) * dailyRateCents
	if record["SEG"] == "02" {
		price = price * 9 / 10
	}
	limit, err := strconv.ParseInt(record["CRDT_LMT"], 10, 64)
	if err != nil {
		return Booking{}, err
	}
	if price > limit {
		return Booking{}, &RefusedError{Reason: "over credit limit"}
	}
	return Booking{
		BookingID: bookingID, CustomerID: customerID, Vehicle: vehicle, Days: days, PriceCents: price,
		ChargeID: s.ledger.Post(customerID, bookingID, price),
	}, nil
}
