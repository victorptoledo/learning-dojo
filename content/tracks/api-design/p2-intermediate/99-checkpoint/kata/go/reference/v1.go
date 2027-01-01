package customers

import (
	"fmt"
	"net/http"
	"strings"
)

// Version 1, frozen: the representation the mobile app knows, computed from the new model, and
// marked deprecated with a sunset date and a link to its successor.

const (
	// RFC 9745: 2026-11-01T00:00:00Z as a structured-field date.
	deprecation = "@1793491200"
	// RFC 8594: after this date version 1 may stop answering.
	sunset         = "Tue, 01 Jun 2027 00:00:00 GMT"
	migrationGuide = `<https://api.dojo.example/docs/migrate-to-v2>; rel="deprecation"`
)

// customerV1 is what version 1 clients read.
type customerV1 struct {
	ID     int64   `json:"id"`
	Name   string  `json:"name"`
	Email  string  `json:"email"`
	Phone  *string `json:"phone"`
	Status Status  `json:"status"`
}

func representV1(customer Customer, header http.Header) any {
	header.Set("Deprecation", deprecation)
	header.Set("Sunset", sunset)
	header.Set("Link", fmt.Sprintf(`</v2/customers/%d>; rel="successor-version", %s`, customer.ID, migrationGuide))
	status := customer.Status
	if status != Active {
		// Old clients have a closed enum: the new SUSPENDED is, for them, INACTIVE.
		status = Inactive
	}
	name := strings.TrimSpace(customer.GivenName + " " + customer.FamilyName)
	return customerV1{customer.ID, name, customer.Emails[0], customer.PhoneNumber, status}
}

// signupV1 is what version 1 clients send.
type signupV1 struct {
	Name  string  `json:"name"`
	Email string  `json:"email"`
	Phone *string `json:"phone"`
}

func (s signupV1) customer() (Customer, error) {
	name := strings.TrimSpace(s.Name)
	if name == "" {
		return Customer{}, fmt.Errorf("%w: name must not be blank", ErrInvalid)
	}
	if !IsEmail(s.Email) {
		return Customer{}, fmt.Errorf("%w: email must be a valid address", ErrInvalid)
	}
	given, family, _ := strings.Cut(name, " ")
	return Customer{
		GivenName: given, FamilyName: strings.TrimSpace(family), Emails: []string{s.Email},
		PhoneNumber: s.Phone, Status: Active,
	}, nil
}
