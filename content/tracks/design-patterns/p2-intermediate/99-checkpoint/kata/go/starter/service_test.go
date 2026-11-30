// Characterisation tests: they pin today's behaviour of QuoteService, so they pass before and
// after the refactoring. Keep them green while you move the code.
package quotes_test

import (
	"slices"
	"testing"

	"dojo/quotes"
)

func TestAPlainQuoteOnlyPaysTax(t *testing.T) {
	audit, mail := &quotes.AuditLog{}, &quotes.SalesTeamMail{}
	quote, err := quotes.NewQuoteService(audit, mail).Quote("ana", "chair", 2, 5000, false, "", false)
	if err != nil || quote.Cents != 12_300 || !slices.Equal(quote.Adjustments, []string{"tax 23%"}) {
		t.Errorf("got %+v, %v", quote, err)
	}
	if !slices.Equal(audit.Entries(), []string{"ana chair x2 = 12300"}) || len(mail.Outbox()) != 0 {
		t.Errorf("audit %v, mail %v", audit.Entries(), mail.Outbox())
	}
}

func TestEveryRuleAppliesInOrder(t *testing.T) {
	audit, mail := &quotes.AuditLog{}, &quotes.SalesTeamMail{}
	quote, _ := quotes.NewQuoteService(audit, mail).Quote("bo", "desk", 10, 10_000, true, "SAVE5", true)
	// 100000 -5% = 95000, -10% = 85500, -500 = 85000, +1500 = 86500, +23% = 106395
	want := []string{"bulk -5%", "vip -10%", "coupon SAVE5", "express +15.00", "tax 23%"}
	if quote.Cents != 106_395 || !slices.Equal(quote.Adjustments, want) {
		t.Errorf("got %+v", quote)
	}
	if !slices.Equal(mail.Outbox(), []string{"Big quote for bo: 106395"}) {
		t.Errorf("mail %v", mail.Outbox())
	}
}

func TestBadRequestsAreRefused(t *testing.T) {
	service := quotes.NewQuoteService(&quotes.AuditLog{}, &quotes.SalesTeamMail{})
	if _, err := service.Quote(" ", "desk", 1, 100, false, "", false); err == nil {
		t.Errorf("a blank customer should be refused")
	}
	if _, err := service.Quote("ana", "desk", 0, 100, false, "", false); err == nil {
		t.Errorf("a zero quantity should be refused")
	}
}
