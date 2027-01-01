package statements

import (
	"math/big"
)

// Rate is an exchange rate in whole millionths: 0.9137 is 913_700.
type Rate int64

// One is the rate between a currency and itself.
const One Rate = 1_000_000

// RateQuote is a rate, and whether it is an old one because the rates service could not answer.
type RateQuote struct {
	Rate  Rate
	Stale bool
}

// Convert returns the cents times the rate. Half a cent goes to the even neighbour.
func (r Rate) Convert(cents int64) int64 {
	product := new(big.Int).Mul(big.NewInt(cents), big.NewInt(int64(r)))
	quotient, rest := new(big.Int).QuoRem(product, big.NewInt(int64(One)), new(big.Int))
	twice := 2 * rest.Int64() // the sign of the product
	result := quotient.Int64()
	if distance := max(twice, -twice); distance > int64(One) || distance == int64(One) && result%2 != 0 {
		result += int64(product.Sign())
	}
	return result
}
