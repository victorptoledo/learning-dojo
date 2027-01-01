package infra

// FxAPIRates is the adapter: it provides the domain's port with the currency API.
type FxAPIRates struct {
	client FxAPIClient
}

func NewFxAPIRates(client FxAPIClient) FxAPIRates {
	return FxAPIRates{client: client}
}

func (r FxAPIRates) ToEuro(currency string) (int64, error) {
	return r.client.Quote(currency + "EUR")
}
