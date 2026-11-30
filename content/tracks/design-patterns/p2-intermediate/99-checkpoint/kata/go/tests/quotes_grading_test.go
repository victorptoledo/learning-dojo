package quotes_test

import (
	"go/ast"
	"go/token"
	"slices"
	"strings"
	"testing"

	"dojo/quotes"
)

func request(t *testing.T, customer, product string, options ...quotes.Option) quotes.QuoteRequest {
	t.Helper()
	r, err := quotes.NewQuoteRequest(customer, product, options...)
	if err != nil {
		t.Fatalf("NewQuoteRequest failed: %v", err)
	}
	return r
}

func desk(t *testing.T, options ...quotes.Option) quotes.QuoteRequest {
	t.Helper()
	return request(t, "cy", "desk", append([]quotes.Option{quotes.WithUnitCents(10_000)}, options...)...)
}

func TestTheRequestHasDefaultsAndValidates(t *testing.T) {
	r := request(t, "ana", "pen")
	if r != (quotes.QuoteRequest{Customer: "ana", Product: "pen", Quantity: 1}) {
		t.Errorf("defaults: %+v", r)
	}
	if _, err := quotes.NewQuoteRequest(" ", "pen"); err == nil || err.Error() != "customer is required" {
		t.Errorf("got %v", err)
	}
	for _, options := range [][]quotes.Option{{quotes.WithQuantity(0)}, {quotes.WithUnitCents(-1)}} {
		if _, err := quotes.NewQuoteRequest("cy", "desk", options...); err == nil {
			t.Errorf("a bad option should be refused")
		}
	}
	if _, err := quotes.NewQuoteRequest("a", ""); err == nil {
		t.Errorf("a missing product should be refused")
	}
}

func TestTheStandardStepsPriceLikeBefore(t *testing.T) {
	engine := quotes.NewQuoteEngine(quotes.Standard())
	quote := engine.Quote(desk(t, quotes.WithQuantity(12), quotes.VIP(), quotes.WithCoupon("SAVE5")))
	// 120000 -5% = 114000, -10% = 102600, -500 = 102100, +23% = 125583
	if quote.Cents != 125_583 || !slices.Equal(quote.Adjustments, []string{"bulk -5%", "vip -10%", "coupon SAVE5", "tax 23%"}) {
		t.Errorf("got %+v", quote)
	}
	free := engine.Quote(request(t, "ana", "free sample"))
	if free.Customer != "ana" || free.Cents != 0 || !slices.Equal(free.Adjustments, []string{"tax 23%"}) {
		t.Errorf("got %+v", free)
	}
	if tiny := engine.Quote(request(t, "b", "x", quotes.WithUnitCents(300), quotes.WithCoupon("SAVE5"))); tiny.Cents != 0 {
		t.Errorf("a coupon never makes the price negative, got %d", tiny.Cents)
	}
}

func TestEachStepWorksAlone(t *testing.T) {
	r := desk(t, quotes.WithQuantity(10), quotes.Express())
	start := quotes.Quote{Customer: "cy", Cents: 100_000}
	if got := quotes.BulkDiscount(r, start).Cents; got != 95_000 {
		t.Errorf("BulkDiscount = %d", got)
	}
	if got := quotes.VIPDiscount(r, start); got.Cents != start.Cents || len(got.Adjustments) != 0 {
		t.Errorf("a step that does not apply returns the quote unchanged, got %+v", got)
	}
	if got := quotes.ExpressShipping(r, start).Cents; got != 101_500 {
		t.Errorf("ExpressShipping = %d", got)
	}
	if got := quotes.Tax(r, start).Cents; got != 123_000 {
		t.Errorf("Tax = %d", got)
	}
}

func TestAdjustedNeverSharesTheAdjustments(t *testing.T) {
	base := quotes.Quote{Customer: "x", Cents: 1, Adjustments: make([]string, 1, 4)}
	a, b := base.Adjusted(2, "a"), base.Adjusted(3, "b")
	if a.Adjustments[1] != "a" || b.Adjustments[1] != "b" || len(base.Adjustments) != 1 {
		t.Errorf("Adjusted must copy the adjustments, not append to the shared array: %v %v", a.Adjustments, b.Adjustments)
	}
}

func TestNewStepsPlugInAnywhereInTheChain(t *testing.T) {
	halfPrice := func(_ quotes.QuoteRequest, q quotes.Quote) quotes.Quote {
		return q.Adjusted(q.Cents/2, "black friday -50%")
	}
	steps := quotes.Standard()
	steps = slices.Insert(steps, len(steps)-1, quotes.PricingStep(halfPrice))
	quote := quotes.NewQuoteEngine(steps).Quote(desk(t, quotes.WithQuantity(2)))
	if quote.Cents != 12_300 || !slices.Equal(quote.Adjustments, []string{"black friday -50%", "tax 23%"}) {
		t.Errorf("got %+v", quote)
	}
	if got := quotes.NewQuoteEngine(nil).Quote(desk(t, quotes.WithQuantity(2))).Cents; got != 20_000 {
		t.Errorf("no steps: %d", got)
	}
}

func TestListenersHearEveryQuoteUntilTheyUnsubscribe(t *testing.T) {
	engine := quotes.NewQuoteEngine(quotes.Standard())
	var heard []string
	unsubscribe := engine.Subscribe(func(r quotes.QuoteRequest, q quotes.Quote) {
		heard = append(heard, r.Product)
	})
	engine.Quote(desk(t))
	unsubscribe()
	unsubscribe()
	engine.Quote(desk(t))
	if !slices.Equal(heard, []string{"desk"}) {
		t.Errorf("heard %v", heard)
	}
}

func TestAFailingListenerBreaksNeitherTheQuoteNorTheOthers(t *testing.T) {
	engine := quotes.NewQuoteEngine(quotes.Standard())
	var heard []int64
	engine.Subscribe(func(quotes.QuoteRequest, quotes.Quote) { panic("mail server down") })
	engine.Subscribe(func(_ quotes.QuoteRequest, q quotes.Quote) { heard = append(heard, q.Cents) })
	if got := engine.Quote(desk(t)).Cents; got != 12_300 {
		t.Errorf("got %d", got)
	}
	if !slices.Equal(heard, []int64{12_300}) || engine.FailedNotifications() != 1 {
		t.Errorf("heard %v, failed %d", heard, engine.FailedNotifications())
	}
}

func TestTheOldServiceStillAuditsAndMails(t *testing.T) {
	audit, mail := &quotes.AuditLog{}, &quotes.SalesTeamMail{}
	service := quotes.NewQuoteService(audit, mail)
	_, _ = service.Quote("dee", "sofa", 1, 90_000, false, "", false)
	_, _ = service.Quote("eve", "lamp", 1, 1_000, false, "SAVE5", false)
	if !slices.Equal(audit.Entries(), []string{"dee sofa x1 = 110700", "eve lamp x1 = 615"}) {
		t.Errorf("audit %v", audit.Entries())
	}
	if !slices.Equal(mail.Outbox(), []string{"Big quote for dee: 110700"}) {
		t.Errorf("mail %v", mail.Outbox())
	}
}

func TestStructureTheEngineKnowsNoRuleAndNoListener(t *testing.T) {
	file := source(t, "engine.go")
	ast.Inspect(file, func(n ast.Node) bool {
		switch e := n.(type) {
		case *ast.Ident:
			for _, forbidden := range []string{"vip", "express", "coupon", "audit", "mail"} {
				if strings.Contains(strings.ToLower(e.Name), forbidden) {
					t.Errorf("QuoteEngine should only run steps and notify listeners; found %s", e.Name)
				}
			}
		case *ast.BasicLit:
			value := strings.ReplaceAll(e.Value, "_", "")
			if e.Kind == token.INT && (value == "23" || value == "100000") || strings.Contains(e.Value, "SAVE5") {
				t.Errorf("QuoteEngine should know no rule; found %s", e.Value)
			}
		}
		return true
	})
}
