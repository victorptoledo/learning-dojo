package shipping

import "errors"

// ShippingRule is one way of pricing a parcel: the strategy. A rule that cannot ship a
// parcel returns an error.
type ShippingRule func(parcel Parcel) (int64, error)

// Standard is 499, plus 150 per started kilo above 2 kg, plus 700 abroad and 300 if fragile.
func Standard(parcel Parcel) (int64, error) {
	price := 499 + startedKilos(parcel.Grams-2000)*150
	if abroad(parcel) {
		price += 700
	}
	return price + fragileSurcharge(parcel), nil
}

// Express is 1299 plus 250 per started kilo, doubled abroad, then 300 more if fragile.
func Express(parcel Parcel) (int64, error) {
	price := 1299 + startedKilos(parcel.Grams)*250
	if abroad(parcel) {
		price *= 2
	}
	return price + fragileSurcharge(parcel), nil
}

// Pickup is 199, for parcels up to 10 kg in PT.
func Pickup(parcel Parcel) (int64, error) {
	if parcel.Grams > 10_000 {
		return 0, errors.New("pickup points take parcels up to 10 kg")
	}
	if abroad(parcel) {
		return 0, errors.New("pickup points exist only in PT")
	}
	return 199, nil
}

// Freight is 4500 plus 80 per started kilo, from 30 kg.
func Freight(parcel Parcel) (int64, error) {
	if parcel.Grams < 30_000 {
		return 0, errors.New("freight starts at 30 kg")
	}
	return 4500 + startedKilos(parcel.Grams)*80, nil
}

// BuiltIn returns the rules the shop offers today, by method name.
func BuiltIn() map[string]ShippingRule {
	return map[string]ShippingRule{"standard": Standard, "express": Express, "pickup": Pickup, "freight": Freight}
}

func startedKilos(grams int) int64 {
	if grams <= 0 {
		return 0
	}
	return int64((grams + 999) / 1000)
}

func abroad(parcel Parcel) bool { return parcel.Country != "PT" }

func fragileSurcharge(parcel Parcel) int64 {
	if parcel.Fragile {
		return 300
	}
	return 0
}
