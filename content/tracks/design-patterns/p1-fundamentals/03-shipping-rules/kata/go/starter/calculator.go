package shipping

import "fmt"

// ShippingCalculator prices a parcel for a shipping method. Every new carrier means another
// branch here, and the rules of one method cannot be used or tested on their own.
type ShippingCalculator struct{}

// DefaultCalculator is the calculator with the shop's methods.
func DefaultCalculator() ShippingCalculator {
	return ShippingCalculator{}
}

// QuoteCents prices parcel for method, or says why it cannot.
func (ShippingCalculator) QuoteCents(method string, parcel Parcel) (int64, error) {
	if method == "standard" {
		var price int64 = 499
		if parcel.Grams > 2000 {
			extraKilos := int64((parcel.Grams - 2000 + 999) / 1000)
			price += extraKilos * 150
		}
		if parcel.Country != "PT" {
			price += 700
		}
		if parcel.Fragile {
			price += 300
		}
		return price, nil
	} else if method == "express" {
		kilos := int64((parcel.Grams + 999) / 1000)
		price := 1299 + kilos*250
		if parcel.Country != "PT" {
			price = price * 2
		}
		if parcel.Fragile {
			price += 300
		}
		return price, nil
	} else if method == "pickup" {
		if parcel.Grams > 10_000 {
			return 0, fmt.Errorf("pickup points take parcels up to 10 kg")
		}
		if parcel.Country != "PT" {
			return 0, fmt.Errorf("pickup points exist only in PT")
		}
		return 199, nil
	} else if method == "freight" {
		if parcel.Grams < 30_000 {
			return 0, fmt.Errorf("freight starts at 30 kg")
		}
		kilos := int64((parcel.Grams + 999) / 1000)
		return 4500 + kilos*80, nil
	}
	return 0, fmt.Errorf("unknown shipping method: %s", method)
}
