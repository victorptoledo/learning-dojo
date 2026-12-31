package dojo_test

import (
	"errors"
	"slices"
	"testing"

	"dojo/rentals"
	"dojo/rentals/billing"
	"dojo/rentals/billing/charging"
	"dojo/rentals/booking"
	"dojo/rentals/booking/acl"
)

var gradingRows = [][5]string{
	{"C-1", "LOVELACE, ADA", "A", "000050000", "01"},
	{"C-2", "HOPPER, GRACE BREWSTER", "A", "000100000", "02"},
	{"C-3", "BABBAGE, CHARLES", "S", "000100000", "01"},
	{"C-4", "TURING, ALAN", "X", "000100000", "01"},
	{"C-5", "KNUTH, DONALD", "P", "000100000", "01"},
}

func wantRefused(t *testing.T, s *booking.Service, customerID string, days int, dailyRateCents int64, reason string) {
	t.Helper()
	var refusal *booking.RefusedError
	if _, err := s.Book("B-0", customerID, "Car", days, dailyRateCents); !errors.As(err, &refusal) || refusal.Reason != reason {
		t.Errorf("Book for %s returned %v, want the refusal %q", customerID, err, reason)
	}
}

func wantCharges(t *testing.T, service billing.Billing, want ...billing.ChargeReceipt) {
	t.Helper()
	if got := service.Charges(); !slices.Equal(got, want) {
		t.Errorf("charges = %v, want %v", got, want)
	}
}

func TestTheACLTranslatesNamesStandingsLimitsAndSegments(t *testing.T) {
	directory := acl.NewDirectory(newCRM(gradingRows...))
	for _, want := range []booking.Customer{
		{ID: "C-1", DisplayName: "Ada Lovelace", Standing: booking.Good, CreditLimitCents: 50_000},
		{ID: "C-2", DisplayName: "Grace Brewster Hopper", Standing: booking.Good, CreditLimitCents: 100_000, Business: true},
		{ID: "C-3", DisplayName: "Charles Babbage", Standing: booking.Suspended, CreditLimitCents: 100_000},
		{ID: "C-4", DisplayName: "Alan Turing", Standing: booking.Closed, CreditLimitCents: 100_000},
	} {
		if got, err := directory.Find(want.ID); err != nil || got != want {
			t.Errorf("Find(%s) = %v, %v; want %v", want.ID, got, err, want)
		}
	}
	if _, err := directory.Find("C-9"); !errors.Is(err, booking.ErrUnknownCustomer) {
		t.Errorf("Find(C-9) returned %v, want ErrUnknownCustomer", err)
	}
	if _, err := directory.Find("C-5"); err == nil || errors.Is(err, booking.ErrUnknownCustomer) {
		t.Errorf("an unknown CRM status returned %v, want an error of its own", err)
	}
}

func TestPricesAndCharges(t *testing.T) {
	r := rentals.New(newCRM(gradingRows...))
	wantBooked(t, r.Booking, booking.Booking{BookingID: "B-1", CustomerID: "C-1", Vehicle: "VW Golf", Days: 3, PriceCents: 15_000, ChargeID: "CH-1"}, 5000)
	wantBooked(t, r.Booking, booking.Booking{BookingID: "B-2", CustomerID: "C-2", Vehicle: "Van", Days: 3, PriceCents: 8999, ChargeID: "CH-2"}, 3333)
	wantCharges(t, r.Billing,
		billing.ChargeReceipt{ChargeID: "CH-1", CustomerID: "C-1", Reference: "B-1", AmountCents: 15_000},
		billing.ChargeReceipt{ChargeID: "CH-2", CustomerID: "C-2", Reference: "B-2", AmountCents: 8999})
}

func TestTheCreditLimitIsCheckedAfterTheDiscount(t *testing.T) {
	r := rentals.New(newCRM(gradingRows...))
	wantRefused(t, r.Booking, "C-1", 10, 5001, "over credit limit")
	wantRefused(t, r.Booking, "C-2", 10, 11_112, "over credit limit")
	wantCharges(t, r.Billing)
	wantBooked(t, r.Booking, booking.Booking{BookingID: "B-3", CustomerID: "C-1", Vehicle: "Car", Days: 10, PriceCents: 50_000, ChargeID: "CH-1"}, 5000)
	wantBooked(t, r.Booking, booking.Booking{BookingID: "B-5", CustomerID: "C-2", Vehicle: "Van", Days: 10, PriceCents: 99_999, ChargeID: "CH-2"}, 11_111)
}

func TestSuspendedAndClosedCustomersAreRefused(t *testing.T) {
	r := rentals.New(newCRM(gradingRows...))
	wantRefused(t, r.Booking, "C-3", 1, 100, "customer is suspended")
	wantRefused(t, r.Booking, "C-4", 1, 100, "customer is closed")
	wantCharges(t, r.Billing)
}

func TestBadInputIsAnError(t *testing.T) {
	r := rentals.New(newCRM(gradingRows...))
	if _, err := r.Booking.Book("B-9", "C-9", "Car", 1, 100); !errors.Is(err, booking.ErrUnknownCustomer) {
		t.Errorf("an unknown customer returned %v, want ErrUnknownCustomer", err)
	}
	if _, err := r.Booking.Book("B-9", "C-1", "Car", 0, 100); err == nil {
		t.Error("zero days should be an error")
	}
	wantCharges(t, r.Billing)
}

type anyCustomer struct{}

func (anyCustomer) Find(customerID string) (booking.Customer, error) {
	return booking.Customer{ID: customerID, DisplayName: "Someone", Standing: booking.Good, CreditLimitCents: 1000}, nil
}

type fakeBilling struct{ requests []billing.ChargeRequest }

func (f *fakeBilling) Charge(request billing.ChargeRequest) billing.ChargeReceipt {
	f.requests = append(f.requests, request)
	return billing.ChargeReceipt{ChargeID: "X-1"}
}

func (f *fakeBilling) Charges() []billing.ChargeReceipt { return nil }

func TestBookingWorksWithAnyDirectoryAndBilling(t *testing.T) {
	charges := &fakeBilling{}
	wantBooked(t, booking.NewService(anyCustomer{}, charges), booking.Booking{
		BookingID: "B-1", CustomerID: "Z-1", Vehicle: "Bike", Days: 2, PriceCents: 600, ChargeID: "X-1",
	}, 300)
	if want := []billing.ChargeRequest{{CustomerID: "Z-1", Reference: "B-1", AmountCents: 600}}; !slices.Equal(charges.requests, want) {
		t.Errorf("billing was asked for %v, want %v", charges.requests, want)
	}
}

func TestBillingNumbersItsCharges(t *testing.T) {
	service := charging.NewService()
	first := service.Charge(billing.ChargeRequest{CustomerID: "a", Reference: "r1", AmountCents: 10})
	second := service.Charge(billing.ChargeRequest{CustomerID: "b", Reference: "r2", AmountCents: 20})
	if want := (billing.ChargeReceipt{ChargeID: "CH-1", CustomerID: "a", Reference: "r1", AmountCents: 10}); first != want {
		t.Errorf("Charge = %v, want %v", first, want)
	}
	if second.ChargeID != "CH-2" {
		t.Errorf("the second charge is %q, want CH-2", second.ChargeID)
	}
	wantCharges(t, service, first, second)
}
