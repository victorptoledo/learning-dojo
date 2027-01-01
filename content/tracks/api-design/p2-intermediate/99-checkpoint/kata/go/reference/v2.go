package customers

import (
	"fmt"
	"net/http"
	"regexp"
	"strings"
)

// Version 2: the new model, under its own path. Same customers, another representation.

// customerV2 is what version 2 clients read.
type customerV2 struct {
	ID          int64    `json:"id"`
	GivenName   string   `json:"givenName"`
	FamilyName  string   `json:"familyName"`
	Emails      []string `json:"emails"`
	PhoneNumber *string  `json:"phoneNumber"`
	Status      Status   `json:"status"`
	Country     *string  `json:"country"`
}

func representV2(c Customer, _ http.Header) any {
	body := customerV2{c.ID, c.GivenName, c.FamilyName, c.Emails, c.PhoneNumber, c.Status, nil}
	if c.Country != "" {
		body.Country = &c.Country
	}
	return body
}

// signupV2 is what version 2 clients send.
type signupV2 struct {
	GivenName   string   `json:"givenName"`
	FamilyName  *string  `json:"familyName"`
	Emails      []string `json:"emails"`
	PhoneNumber *string  `json:"phoneNumber"`
	Country     string   `json:"country"`
}

var countryCode = regexp.MustCompile(`^[A-Z]{2}$`)

func (s signupV2) customer() (Customer, error) {
	switch {
	case strings.TrimSpace(s.GivenName) == "":
		return Customer{}, fmt.Errorf("%w: givenName must not be blank", ErrInvalid)
	case s.FamilyName == nil:
		return Customer{}, fmt.Errorf("%w: familyName must be there, even if it is empty", ErrInvalid)
	case len(s.Emails) == 0:
		return Customer{}, fmt.Errorf("%w: emails must not be empty", ErrInvalid)
	case !countryCode.MatchString(s.Country):
		return Customer{}, fmt.Errorf("%w: country must be two uppercase letters", ErrInvalid)
	}
	for _, email := range s.Emails {
		if !IsEmail(email) {
			return Customer{}, fmt.Errorf("%w: %q is not a valid address", ErrInvalid, email)
		}
	}
	return Customer{
		GivenName: s.GivenName, FamilyName: *s.FamilyName, Emails: s.Emails,
		PhoneNumber: s.PhoneNumber, Status: Active, Country: s.Country,
	}, nil
}
