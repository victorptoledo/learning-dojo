package dojo_test

import (
	"reflect"
	"slices"
	"strings"
	"testing"

	"dojo/shop"
	"dojo/shop/application"
	"dojo/shop/domain"
	"dojo/shop/infra"
)

// fixedRate is a fake: always the same answer, and a list of what was asked.
type fixedRate struct {
	millionths int64
	asked      []string
}

func (r *fixedRate) ToEuro(currency string) (int64, error) {
	r.asked = append(r.asked, currency)
	return r.millionths, nil
}

var _ domain.ExchangeRates = infra.NewFxAPIRates(infra.FxAPIClient{})

func wantCents(t *testing.T, got int64, err error, want int64) {
	t.Helper()
	if err != nil || got != want {
		t.Errorf("got %d, %v; want %d", got, err, want)
	}
}

func TestStructureTheDomainKnowsNeitherApplicationNorInfra(t *testing.T) {
	uses, ok := gradingScan("dojo/shop")["dojo/shop/domain"]
	if !ok {
		t.Fatal("the scan found no domain package")
	}
	for _, used := range uses {
		if strings.HasPrefix(used, "dojo/shop/") {
			t.Errorf("the domain still uses %s", used)
		}
	}
}

func TestStructureExchangeRatesIsAPort(t *testing.T) {
	if reflect.TypeFor[domain.ExchangeRates]().Kind() != reflect.Interface {
		t.Error("domain.ExchangeRates should be an interface")
	}
}

func TestConvertsWithTheRatesItIsGiven(t *testing.T) {
	rates := &fixedRate{millionths: 1_500_000}
	got, err := domain.NewPriceConverter(rates).ToEuroCents(1000, "CHF")
	wantCents(t, got, err, 1500)
	if !slices.Equal(rates.asked, []string{"CHF"}) {
		t.Errorf("asked for %v, want CHF once", rates.asked)
	}
}

func TestRoundsHalfEvenToWholeCents(t *testing.T) {
	converter := domain.NewPriceConverter(&fixedRate{millionths: 170_000})
	got, err := converter.ToEuroCents(250, "BRL")
	wantCents(t, got, err, 42)
	got, err = converter.ToEuroCents(150, "BRL")
	wantCents(t, got, err, 26)
}

func TestEuroIsNeverLookedUp(t *testing.T) {
	rates := &fixedRate{millionths: 2_000_000}
	got, err := domain.NewPriceConverter(rates).ToEuroCents(999, "EUR")
	wantCents(t, got, err, 999)
	if len(rates.asked) != 0 {
		t.Errorf("asked for %v, want nothing", rates.asked)
	}
}

func TestTheAdapterAsksTheClientForThePairToEuro(t *testing.T) {
	rates := infra.NewFxAPIRates(infra.FxAPIClient{})
	got, err := rates.ToEuro("GBP")
	wantCents(t, got, err, 1_170_000)
	if _, err := rates.ToEuro("JPY"); err == nil {
		t.Error("a currency without a quote should be an error")
	}
}

func TestPlaceOrderStoresTheRowAndReturnsEuros(t *testing.T) {
	table := &infra.OrderTable{}
	useCase := application.NewPlaceOrder(table, domain.NewPriceConverter(&fixedRate{millionths: 2_000_000}))
	order := newOrder(t, "o-7", "USD",
		domain.OrderLine{SKU: "pen", Quantity: 3, UnitPriceCents: 150},
		domain.OrderLine{SKU: "ink", Quantity: 1, UnitPriceCents: 400})
	got, err := useCase.Place(order)
	wantCents(t, got, err, 1700)
	if want := []infra.OrderRow{{ID: "o-7", LineCount: 2, TotalEuroCents: 1700}}; !slices.Equal(table.All(), want) {
		t.Errorf("rows = %v, want %v", table.All(), want)
	}
}

func TestTheShopWiresTheRealClient(t *testing.T) {
	table := &infra.OrderTable{}
	line := domain.OrderLine{SKU: "map", Quantity: 1, UnitPriceCents: 1000}
	got, err := shop.PlaceOrder(table).Place(newOrder(t, "o-8", "GBP", line))
	wantCents(t, got, err, 1170)
	if _, err := shop.PlaceOrder(table).Place(newOrder(t, "o-9", "JPY", line)); err == nil {
		t.Error("an order in a currency without a quote should be an error")
	}
	if len(table.All()) != 1 {
		t.Errorf("rows = %v, want only o-8", table.All())
	}
}
