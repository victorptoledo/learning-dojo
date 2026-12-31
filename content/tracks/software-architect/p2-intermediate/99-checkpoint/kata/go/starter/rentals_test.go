package dojo_test

import (
	"testing"

	"dojo/legacy/crm"
	"dojo/rentals"
	"dojo/rentals/booking"
	"dojo/rentals/booking/acl"
)

func newCRM(rows ...[5]string) *crm.Client {
	client := crm.NewClient()
	for _, row := range rows {
		client.Load(row[0], map[string]string{"CUST_NM": row[1], "STAT_CD": row[2], "CRDT_LMT": row[3], "SEG": row[4]})
	}
	return client
}

func wantBooked(t *testing.T, s *booking.Service, want booking.Booking, dailyRateCents int64) {
	t.Helper()
	got, err := s.Book(want.BookingID, want.CustomerID, want.Vehicle, want.Days, dailyRateCents)
	if err != nil || got != want {
		t.Errorf("Book = %v, %v; want %v", got, err, want)
	}
}

func TestTheCRMRecordIsTranslated(t *testing.T) {
	client := newCRM([5]string{"C-1", "LOVELACE, ADA", "A", "000050000", "01"})
	want := booking.Customer{ID: "C-1", DisplayName: "Ada Lovelace", Standing: booking.Good, CreditLimitCents: 50_000}
	if got, err := acl.NewDirectory(client).Find("C-1"); err != nil || got != want {
		t.Errorf("Find(C-1) = %v, %v; want %v", got, err, want)
	}
}

func TestABookingIsCharged(t *testing.T) {
	r := rentals.New(newCRM([5]string{"C-1", "LOVELACE, ADA", "A", "000050000", "01"}))
	wantBooked(t, r.Booking, booking.Booking{
		BookingID: "B-1", CustomerID: "C-1", Vehicle: "VW Golf", Days: 3, PriceCents: 15_000, ChargeID: "CH-1",
	}, 5000)
	if got := r.Billing.Charges(); len(got) != 1 {
		t.Errorf("charges = %v, want one", got)
	}
}
