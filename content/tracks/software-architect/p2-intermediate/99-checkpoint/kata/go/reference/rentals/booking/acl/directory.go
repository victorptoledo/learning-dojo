// Package acl is the anti-corruption layer: the only package that speaks the CRM's language.
package acl

import (
	"fmt"
	"strconv"
	"strings"
	"unicode/utf8"

	"dojo/legacy/crm"
	"dojo/rentals/booking"
)

var standings = map[string]booking.Standing{"A": booking.Good, "S": booking.Suspended, "X": booking.Closed}

// Directory finds booking's customers in the CRM.
type Directory struct {
	client *crm.Client
}

func NewDirectory(client *crm.Client) *Directory {
	return &Directory{client: client}
}

func (d *Directory) Find(customerID string) (booking.Customer, error) {
	record, ok := d.client.FetchCustomer(customerID)
	if !ok {
		return booking.Customer{}, booking.ErrUnknownCustomer
	}
	standing, ok := standings[record["STAT_CD"]]
	if !ok {
		return booking.Customer{}, fmt.Errorf("unknown CRM status %q", record["STAT_CD"])
	}
	limit, err := strconv.ParseInt(record["CRDT_LMT"], 10, 64)
	if err != nil {
		return booking.Customer{}, fmt.Errorf("bad CRM credit limit: %w", err)
	}
	return booking.Customer{
		ID:               customerID,
		DisplayName:      displayName(record["CUST_NM"]),
		Standing:         standing,
		CreditLimitCents: limit,
		Business:         record["SEG"] == "02",
	}, nil
}

// displayName turns "HOPPER, GRACE BREWSTER" into "Grace Brewster Hopper".
func displayName(crmName string) string {
	family, given, _ := strings.Cut(crmName, ",")
	words := strings.Fields(given + " " + family)
	for i, word := range words {
		_, first := utf8.DecodeRuneInString(word)
		words[i] = word[:first] + strings.ToLower(word[first:])
	}
	return strings.Join(words, " ")
}
