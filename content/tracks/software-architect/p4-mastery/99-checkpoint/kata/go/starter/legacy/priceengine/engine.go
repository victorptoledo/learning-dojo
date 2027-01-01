// Package priceengine is the pricing engine from 2009. A library: do not change it. Every
// rounding step is integer division, and the shop's invoices depend on it.
package priceengine

import (
	"errors"
)

// Calc prices a line. cat is "BK" books, "EL" electronics or "GR" grocery; unit is the unit price
// in cents; custType is "M" member or "G" guest.
func Calc(cat string, unit int64, qty int, custType string) (int64, error) {
	if qty < 1 || unit < 0 {
		return 0, errors.New("bad line")
	}
	if custType != "M" && custType != "G" {
		return 0, errors.New("bad customer type " + custType)
	}
	t := unit * int64(qty)
	switch cat {
	case "BK":
		if custType == "M" {
			t = t * 95 / 100
		}
		if qty >= 10 {
			t = t * 90 / 100
		}
		return t, nil
	case "EL":
		if qty >= 3 {
			t = t * 97 / 100
		}
		return t + 150*int64(qty), nil
	case "GR":
		if t < 1000 {
			t = t + 300
		}
		if custType == "M" {
			t = t * 90 / 100
		}
		return t, nil
	}
	return 0, errors.New("unknown category " + cat)
}
