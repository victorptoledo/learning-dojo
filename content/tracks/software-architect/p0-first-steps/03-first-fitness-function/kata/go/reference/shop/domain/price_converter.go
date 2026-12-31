package domain

// PriceConverter converts prices to euros, which is what the accounts are kept in.
type PriceConverter struct {
	rates ExchangeRates
}

func NewPriceConverter(rates ExchangeRates) *PriceConverter {
	return &PriceConverter{rates: rates}
}

func (c *PriceConverter) ToEuroCents(cents int64, currency string) (int64, error) {
	if currency == "EUR" {
		return cents, nil
	}
	rate, err := c.rates.ToEuro(currency)
	if err != nil {
		return 0, err
	}
	return divideHalfEven(cents*rate, 1_000_000), nil
}
