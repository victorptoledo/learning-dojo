package customers

import "strconv"

// The same questions for the production database, as SQL. The conditions are written a second
// time, and values are glued into the text: a country called x' OR '1'='1 reads every row.

// ActiveInCountry is the SQL for active customers in country.
func ActiveInCountry(country string) string {
	return "SELECT * FROM customers WHERE active = TRUE AND country = '" + country + "'"
}

// LoyalInCountry is the SQL for active customers in country with at least minOrders orders.
func LoyalInCountry(country string, minOrders int) string {
	return "SELECT * FROM customers WHERE active = TRUE AND country = '" + country + "' AND orders >= " + strconv.Itoa(minOrders)
}

// Dormant is the SQL for inactive customers and customers who never ordered.
func Dormant() string {
	return "SELECT * FROM customers WHERE active = FALSE OR orders < 1"
}
