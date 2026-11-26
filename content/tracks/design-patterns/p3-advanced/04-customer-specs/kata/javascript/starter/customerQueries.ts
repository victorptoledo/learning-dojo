// The same questions for the production database, as SQL. The conditions are written a second
// time, and values are glued into the text: a country called x' OR '1'='1 reads every row.

export function activeInCountry(country: string): string {
  return "SELECT * FROM customers WHERE active = TRUE AND country = '" + country + "'";
}

export function loyalInCountry(country: string, minOrders: number): string {
  return "SELECT * FROM customers WHERE active = TRUE AND country = '" + country + "' AND orders >= " + minOrders;
}

export function dormant(): string {
  return "SELECT * FROM customers WHERE active = FALSE OR orders < 1";
}
