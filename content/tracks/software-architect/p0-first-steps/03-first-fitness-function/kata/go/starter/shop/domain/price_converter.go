package domain

import (
	"dojo/shop/infra"
)

// PriceConverter converts prices to euros, which is what the accounts are kept in.
type PriceConverter struct {
	client infra.FxAPIClient
}

func NewPriceConverter() *PriceConverter {
	return &PriceConverter{}
}

func (c *PriceConverter) ToEuroCents(cents int64, currency string) (int64, error) {
	if currency == "EUR" {
		return cents, nil
	}
	rate, err := c.client.Quote(currency + "EUR")
	if err != nil {
		return 0, err
	}
	return divideHalfEven(cents*rate, 1_000_000), nil
}
