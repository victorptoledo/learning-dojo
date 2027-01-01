package dojo_test

import (
	"errors"
	"slices"
	"testing"

	"dojo/shop/pricing"
	"dojo/shop/pricing/strangler"
)

// fake is a pricing that remembers what it was asked.
type fake struct {
	answer func(pricing.Request) (int64, error)
	asked  []pricing.Request
}

func (f *fake) PriceCents(request pricing.Request) (int64, error) {
	f.asked = append(f.asked, request)
	if f.answer != nil {
		return f.answer(request)
	}
	return request.UnitPriceCents * int64(request.Quantity), nil
}

func oneCent(pricing.Request) (int64, error) { return 1, nil }

func one(category pricing.Category, unit int64) pricing.Request {
	return pricing.Request{Category: category, UnitPriceCents: unit, Quantity: 1}
}

func ask(t *testing.T, routed *strangler.Pricing, category pricing.Category, units ...int64) {
	t.Helper()
	for _, unit := range units {
		wantPrice(t, routed, one(category, unit), unit)
	}
}

func wantRoute(t *testing.T, routed *strangler.Pricing, category pricing.Category, mode strangler.Mode) {
	t.Helper()
	if err := routed.Route(category, mode); err != nil || routed.Mode(category) != mode {
		t.Fatalf("Route(%s, %s) = %v, and the mode is %s", category, mode, err, routed.Mode(category))
	}
}

func wantNoCutOver(t *testing.T, routed *strangler.Pricing) {
	t.Helper()
	before := routed.Mode(pricing.Books)
	err := routed.Route(pricing.Books, strangler.Modern)
	if err == nil || err.Error() != "books needs a clean shadow run first" {
		t.Fatalf("Route(books, modern) = %v, want a refusal", err)
	}
	if after := routed.Mode(pricing.Books); after != before {
		t.Errorf("a refused cut-over changed the mode from %s to %s", before, after)
	}
}

func wantMismatches(t *testing.T, routed *strangler.Pricing, want ...strangler.Mismatch) {
	t.Helper()
	if got := routed.Mismatches(); !slices.Equal(got, want) {
		t.Errorf("Mismatches() = %+v, want %+v", got, want)
	}
}

func TestEveryCategoryStartsOnLegacyAndModernIsNeverAsked(t *testing.T) {
	old, young := &fake{}, &fake{}
	routed := strangler.New(old, young)
	for category := range categoryCodes {
		if got := routed.Mode(category); got != strangler.Legacy {
			t.Errorf("%s starts on %s, want legacy", category, got)
		}
	}
	ask(t, routed, pricing.Books, 500)
	if len(old.asked) != 1 || len(young.asked) != 0 {
		t.Errorf("legacy was asked %d times and modern %d, want 1 and 0", len(old.asked), len(young.asked))
	}
}

func TestAShadowRunAsksBothAndAnswersWithLegacy(t *testing.T) {
	young := &fake{answer: oneCent}
	routed := strangler.New(&fake{}, young)
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	ask(t, routed, pricing.Books, 700)
	if !slices.Equal(young.asked, []pricing.Request{one(pricing.Books, 700)}) {
		t.Errorf("modern was asked %+v, want the same question once", young.asked)
	}
	wantMismatches(t, routed, strangler.Mismatch{Request: one(pricing.Books, 700), LegacyCents: 700, Modern: "1"})
}

func TestAMatchingShadowRunLogsNothing(t *testing.T) {
	young := &fake{}
	routed := strangler.New(&fake{}, young)
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	ask(t, routed, pricing.Books, 700)
	wantMismatches(t, routed)
	if len(young.asked) != 1 {
		t.Errorf("modern was asked %d times, want 1", len(young.asked))
	}
}

func TestAFailingModernNeverFailsTheCustomer(t *testing.T) {
	young := &fake{answer: func(pricing.Request) (int64, error) { return 0, errors.New("rule missing") }}
	routed := strangler.New(&fake{}, young)
	wantRoute(t, routed, pricing.Grocery, strangler.Shadow)
	ask(t, routed, pricing.Grocery, 500)
	wantMismatches(t, routed,
		strangler.Mismatch{Request: one(pricing.Grocery, 500), LegacyCents: 500, Modern: "error: rule missing"})
}

func TestAFailingLegacyStillFailsAndModernIsNotAsked(t *testing.T) {
	failure := errors.New("bad line")
	young := &fake{}
	routed := strangler.New(&fake{answer: func(pricing.Request) (int64, error) { return 0, failure }}, young)
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	if got, err := routed.PriceCents(one(pricing.Books, 1)); !errors.Is(err, failure) {
		t.Errorf("PriceCents = %d, %v; want the legacy error", got, err)
	}
	if len(young.asked) != 0 {
		t.Error("modern was asked after legacy failed")
	}
	wantMismatches(t, routed)
}

func TestRoutesArePerCategory(t *testing.T) {
	young := &fake{}
	routed := strangler.New(&fake{}, young)
	wantRoute(t, routed, pricing.Electronics, strangler.Shadow)
	ask(t, routed, pricing.Books, 10)
	if len(young.asked) != 0 || routed.Mode(pricing.Books) != strangler.Legacy {
		t.Error("books should still be legacy only")
	}
}

func TestCuttingOverNeedsThreeCleanComparisons(t *testing.T) {
	routed := strangler.New(&fake{}, &fake{})
	wantNoCutOver(t, routed)
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	ask(t, routed, pricing.Books, 100, 101)
	wantNoCutOver(t, routed)
	ask(t, routed, pricing.Books, 102)
	wantRoute(t, routed, pricing.Books, strangler.Modern)
}

func TestTheComparisonsOfOtherCategoriesDoNotCount(t *testing.T) {
	routed := strangler.New(&fake{}, &fake{})
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	wantRoute(t, routed, pricing.Grocery, strangler.Shadow)
	ask(t, routed, pricing.Grocery, 1, 2, 3, 4, 5)
	wantNoCutOver(t, routed)
}

func TestAMismatchBlocksTheCutOverUntilANewShadowRun(t *testing.T) {
	routed := strangler.New(&fake{}, &fake{answer: func(request pricing.Request) (int64, error) {
		if request.UnitPriceCents == 101 {
			return 0, nil
		}
		return request.UnitPriceCents, nil
	}})
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	ask(t, routed, pricing.Books, 100, 101, 102, 103, 104)
	wantNoCutOver(t, routed)

	// Staying in shadow does not forget the mismatch.
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	ask(t, routed, pricing.Books, 102, 103, 104)
	wantNoCutOver(t, routed)

	wantRoute(t, routed, pricing.Books, strangler.Legacy)
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	ask(t, routed, pricing.Books, 102, 103, 104)
	wantRoute(t, routed, pricing.Books, strangler.Modern)
	wantMismatches(t, routed, strangler.Mismatch{Request: one(pricing.Books, 101), LegacyCents: 101, Modern: "0"})
}

func TestAfterTheCutOverOnlyModernAnswersAndRollbackIsAlwaysAllowed(t *testing.T) {
	old := &fake{}
	routed := strangler.New(old, &fake{})
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	ask(t, routed, pricing.Books, 100, 101, 102)
	wantRoute(t, routed, pricing.Books, strangler.Modern)
	ask(t, routed, pricing.Books, 42)
	if len(old.asked) != 3 {
		t.Errorf("legacy was asked %d times, want only the 3 of the shadow run", len(old.asked))
	}
	wantRoute(t, routed, pricing.Books, strangler.Legacy)
	wantNoCutOver(t, routed)
}

func TestTheMismatchLogCannotBeChangedFromOutside(t *testing.T) {
	routed := strangler.New(&fake{}, &fake{answer: oneCent})
	wantRoute(t, routed, pricing.Books, strangler.Shadow)
	ask(t, routed, pricing.Books, 5)
	routed.Mismatches()[0].Modern = "changed"
	wantMismatches(t, routed, strangler.Mismatch{Request: one(pricing.Books, 5), LegacyCents: 5, Modern: "1"})
}
