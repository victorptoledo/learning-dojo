package domain

// ExchangeRates is a port: what the domain needs to know about currencies, in its own words.
type ExchangeRates interface {
	// ToEuro says how many millionths of a euro one unit of currency is worth.
	ToEuro(currency string) (int64, error)
}
