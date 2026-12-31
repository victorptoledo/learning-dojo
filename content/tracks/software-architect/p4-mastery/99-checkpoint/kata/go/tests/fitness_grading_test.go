package dojo_test

import (
	"slices"
	"strings"
	"testing"

	"dojo/fitness"
)

// wantNoImport checks that a package of the real shop imports nothing from these folders.
func wantNoImport(t *testing.T, pkg string, folders ...string) {
	t.Helper()
	uses, ok := gradingScan("dojo/shop")[pkg]
	if !ok {
		t.Fatalf("the shop has no package %s", pkg)
	}
	for _, used := range uses {
		for _, folder := range folders {
			if used == folder || strings.HasPrefix(used, folder+"/") {
				t.Errorf("%s must not import %s", pkg, used)
			}
		}
	}
}

func wantViolations(t *testing.T, graph fitness.Graph, want ...string) {
	t.Helper()
	if got := fitness.Violations(graph); !slices.Equal(got, want) {
		t.Errorf("violations:\n%s\nwant:\n%s", strings.Join(got, "\n"), strings.Join(want, "\n"))
	}
}

func TestTheCheckoutKnowsOnlyThePricingPort(t *testing.T) {
	const checkout = "dojo/shop/checkout"
	wantNoImport(t, checkout, "dojo/legacy", "dojo/shop/pricing/legacy", "dojo/shop/pricing/modern", "dojo/shop/pricing/strangler")
	if !slices.Contains(gradingScan("dojo/shop")[checkout], "dojo/shop/pricing") {
		t.Error("checkout should use the port in dojo/shop/pricing")
	}
}

func TestTheModernPricingKnowsNeitherTheLegacyNorTheStrangler(t *testing.T) {
	wantNoImport(t, "dojo/shop/pricing/modern", "dojo/legacy", "dojo/shop/pricing/legacy", "dojo/shop/pricing/strangler")
}

func TestTheStranglerAndThePortDoNotKnowTheEngines(t *testing.T) {
	for _, pkg := range []string{"dojo/shop/pricing/strangler", "dojo/shop/pricing"} {
		wantNoImport(t, pkg, "dojo/legacy", "dojo/shop/pricing/legacy", "dojo/shop/pricing/modern")
	}
}

func TestTheLegacyRuleAllowsOnlyTheAdapterAndTheRoot(t *testing.T) {
	wantViolations(t, fitness.Graph{
		"dojo/shop":                      {"dojo/legacy/priceengine"},
		"dojo/shop/app":                  {"dojo/legacy/priceengine"},
		"dojo/shop/cart":                 {"dojo/legacyreports"},
		"dojo/shop/pricing/legacy":       {"dojo/legacy/priceengine", "errors"},
		"dojo/shop/pricing/legacy/codes": {"dojo/legacy/codes"},
		"dojo/shop/pricing/legacytools":  {"dojo/legacy/priceengine"},
		"dojo/shop/reports":              {"dojo/legacy/codes", "dojo/legacy/priceengine"},
	},
		"legacy: dojo/shop/app -> dojo/legacy/priceengine",
		"legacy: dojo/shop/pricing/legacytools -> dojo/legacy/priceengine",
		"legacy: dojo/shop/reports -> dojo/legacy/codes",
		"legacy: dojo/shop/reports -> dojo/legacy/priceengine")
}

func TestTheModernRuleKeepsTheNewCodeClean(t *testing.T) {
	wantViolations(t, fitness.Graph{
		"dojo/shop/pricing/modern":       {"dojo/shop/pricing", "dojo/shop/pricing/legacy"},
		"dojo/shop/pricing/modern/rules": {"dojo/shop/pricing/strangler"},
		"dojo/shop/pricing/strangler":    {"dojo/shop/pricing"},
	},
		"modern: dojo/shop/pricing/modern -> dojo/shop/pricing/legacy",
		"modern: dojo/shop/pricing/modern/rules -> dojo/shop/pricing/strangler")
}

func TestTheAPIRuleKeepsCallersOnThePort(t *testing.T) {
	wantViolations(t, fitness.Graph{
		"dojo/shop":                   {"dojo/shop/pricing/modern"},
		"dojo/shop/checkout":          {"dojo/shop/pricing", "dojo/shop/pricing/modern"},
		"dojo/shop/orders/basket":     {"dojo/shop/pricing/strangler"},
		"dojo/shop/pricing/strangler": {"dojo/shop/pricing"},
	},
		"api: dojo/shop/checkout -> dojo/shop/pricing/modern",
		"api: dojo/shop/orders/basket -> dojo/shop/pricing/strangler")
}

func TestACleanGraphHasNoViolations(t *testing.T) {
	wantViolations(t, fitness.Graph{"dojo/shop/checkout": {"dojo/shop/pricing", "fmt"}})
}

func TestTheBaselineMatchesTheShopExactly(t *testing.T) {
	const left = "legacy: dojo/shop/reports -> dojo/legacy/priceengine"
	if baseline := readBaseline(t); !slices.Equal(baseline, []string{left}) {
		t.Errorf("the baseline is %q, want only the line of the report", baseline)
	}
	wantViolations(t, fitness.Graph(gradingScan("dojo/shop")), left)
}
