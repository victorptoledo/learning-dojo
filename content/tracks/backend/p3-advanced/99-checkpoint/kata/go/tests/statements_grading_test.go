package statements_test

import (
	"context"
	"encoding/json"
	"fmt"
	"math"
	"net/http"
	"net/url"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/statements"
)

var newestFirst = []string{"Rent", "Saved 100% of it", "Coffee", "Refund O'Brien Ltd", "Salary"}

// instance is one instance of the API, with a fake rates service, clock and sleep.
type instance struct {
	t     *testing.T
	api   http.Handler
	store *statements.Store
	rates *statements.FakeRates
	clock *fakeClock
	waits []time.Duration
	// The paths of two accounts.
	ada, bob string
}

const adaID, bobID = 1, 2

func start(t *testing.T) *instance {
	t.Helper()
	store := statements.NewStore()
	store.AddAccount(statements.Account{
		Owner: "ada", Nickname: "Main", Currency: "USD", BalanceCents: 12345, OverdraftLimitCents: 50000,
	})
	store.AddAccount(statements.Account{Owner: "bob", Nickname: "Savings", Currency: "USD", BalanceCents: 777})
	store.AddEntry(adaID, "2026-11-01", "Salary", 300000)
	store.AddEntry(adaID, "2026-11-02", "Refund O'Brien Ltd", 2500)
	store.AddEntry(adaID, "2026-11-03", "Coffee", -450)
	store.AddEntry(adaID, "2026-11-04", "Saved 100% of it", -1000)
	store.AddEntry(adaID, "2026-11-05", "Rent", -120000)
	store.AddEntry(bobID, "2026-11-02", "Bob secret bonus", 999999)
	return startOn(t, store, nil)
}

// startOn starts an instance on a store, with a provider of its own unless it is nil.
func startOn(t *testing.T, store *statements.Store, provider statements.RateProvider) *instance {
	i := &instance{t: t, store: store, rates: statements.NewFakeRates(), clock: newFakeClock()}
	i.ada, i.bob = "/accounts/1", "/accounts/2"
	if provider == nil {
		provider = i.rates
	}
	i.api = statements.New(store, provider, i.clock.now, func(_ context.Context, d time.Duration) error {
		i.waits = append(i.waits, d)
		return nil
	})
	return i
}

func (i *instance) get(path string, status int) answer {
	i.t.Helper()
	return send(i.t, i.api, "GET", path, "", "X-User", "ada").wantStatus(status)
}

func (i *instance) wantCalls(want int, why string) {
	i.t.Helper()
	if got := i.rates.Calls(); got != want {
		i.t.Errorf("the rates service was called %d times, want %d: %s", got, want, why)
	}
}

func (i *instance) wantEntries(query url.Values, want ...string) {
	i.t.Helper()
	list, _ := i.get(i.ada+"/entries?"+query.Encode(), 200).json().([]any)
	got := []string{}
	for _, item := range list {
		got = append(got, fmt.Sprint(item.(map[string]any)["description"]))
	}
	if !slices.Equal(got, want) {
		i.t.Errorf("entries for %v:\n got %q\nwant %q", query, got, want)
	}
}

// API security

func TestTheOwnerSeesTheAccountButNotTheInternalFields(t *testing.T) {
	i := start(t)
	i.get(i.ada, 200).want(map[string]any{
		"id": float64(adaID), "nickname": "Main", "currency": "USD", "balanceCents": float64(12345),
	})
}

func TestAnotherUsersAccountAnswersLikeAMissingOneOnEveryEndpoint(t *testing.T) {
	i := start(t)
	missing := i.get("/accounts/999999", 404).json()
	for _, path := range []string{"", "/entries", "/balance?in=EUR"} {
		i.get(i.bob+path, 404).want(missing)
	}
	send(t, i.api, "PATCH", i.bob, `{"nickname": "mine now"}`, "X-User", "ada").wantStatus(404)
	if account, _ := i.store.Account(bobID); account.Nickname != "Savings" {
		t.Errorf("the nickname of bob's account is %q", account.Nickname)
	}
	i.wantCalls(0, "the caller cannot see the account")
}

func TestARequestWithoutAUserIs401(t *testing.T) {
	i := start(t)
	send(t, i.api, "GET", i.ada, "").wantStatus(401)
}

func TestAPatchChangesTheNicknameAndNothingElse(t *testing.T) {
	i := start(t)
	want, _ := i.store.Account(adaID)
	want.Nickname = "Holiday"
	body := `{"nickname": "Holiday", "owner": "mallory", "balanceCents": 99999999,
		"overdraftLimitCents": 1000000, "currency": "EUR"}`
	send(t, i.api, "PATCH", i.ada, body, "X-User", "ada").wantStatus(200).
		want("Holiday", "nickname").want(12345, "balanceCents")
	if got, _ := i.store.Account(adaID); got != want {
		t.Errorf("account %+v, want %+v", got, want)
	}
}

func TestABlankOrTooLongNicknameIs400(t *testing.T) {
	i := start(t)
	for _, nickname := range []string{"", "  ", strings.Repeat("x", 41)} {
		send(t, i.api, "PATCH", i.ada, fmt.Sprintf(`{"nickname": %q}`, nickname), "X-User", "ada").wantStatus(400)
	}
	if account, _ := i.store.Account(adaID); account.Nickname != "Main" {
		t.Errorf("the nickname is %q", account.Nickname)
	}
}

func TestEntriesFollowTheOrderAndTheSize(t *testing.T) {
	i := start(t)
	i.wantEntries(url.Values{}, newestFirst...)
	i.wantEntries(url.Values{"size": {"2"}}, newestFirst[:2]...)
	i.wantEntries(url.Values{"size": {"100"}}, newestFirst...)
	i.wantEntries(url.Values{"sort": {"bookedOn"}, "size": {"2"}}, "Salary", "Refund O'Brien Ltd")
	i.wantEntries(url.Values{"sort": {"amount"}, "size": {"3"}}, "Rent", "Saved 100% of it", "Coffee")
	i.wantEntries(url.Values{"sort": {"-amount"}, "size": {"3"}}, "Salary", "Refund O'Brien Ltd", "Coffee")
	i.get(i.ada+"/entries?q=coffee", 200).want("2026-11-03", 0, "bookedOn").want(-450, 0, "amount")
}

func TestTheSearchTextIsDataNotSQLAndNotAPattern(t *testing.T) {
	i := start(t)
	i.wantEntries(url.Values{"q": {"o'brien"}}, "Refund O'Brien Ltd")
	i.wantEntries(url.Values{"q": {"COFF"}}, "Coffee")
	i.wantEntries(url.Values{"q": {"100%"}}, "Saved 100% of it")
	i.wantEntries(url.Values{"q": {"_"}})
	i.wantEntries(url.Values{"q": {"' or account_id <> 0 or description like '"}})
}

func TestAnUnknownSortOrSizeIs400(t *testing.T) {
	i := start(t)
	for _, size := range []string{"0", "101", "-1", "all"} {
		i.get(i.ada+"/entries?size="+size, 400)
	}
	for _, sort := range []string{"description", "id", "lower(description)", "amount desc, id"} {
		i.get(i.ada+"/entries?sort="+url.QueryEscape(sort), 400)
	}
}

// Resilience

func TestTheSameCurrencyNeedsNoRate(t *testing.T) {
	i := start(t)
	i.get(i.ada+"/balance?in=USD", 200).
		want(map[string]any{"currency": "USD", "amountCents": float64(12345), "stale": false})
	i.wantCalls(0, "the currency is the same")
}

func TestTimeoutsAreRetriedWithBackoff(t *testing.T) {
	i := start(t)
	i.rates.FailNext(2)
	i.get(i.ada+"/balance?in=EUR", 200).
		want(map[string]any{"currency": "EUR", "amountCents": float64(11280), "stale": false})
	i.wantCalls(3, "two timeouts and an answer")
	if want := []time.Duration{100 * time.Millisecond, 200 * time.Millisecond}; !slices.Equal(i.waits, want) {
		t.Errorf("waits %v, want %v", i.waits, want)
	}
}

func TestAnUnknownCurrencyIs400AndNotRetried(t *testing.T) {
	i := start(t)
	i.get(i.ada+"/balance?in=XYZ", 400)
	i.wantCalls(1, "a wrong request is not retried")
	if len(i.waits) > 0 {
		t.Errorf("waits %v, want none", i.waits)
	}
}

func TestWithoutAKnownRateAnOutageIs503WithRetryAfter(t *testing.T) {
	i := start(t)
	i.rates.SetDown(true)
	i.get(i.ada+"/balance?in=EUR", 503).wantHeader("Retry-After", "30")
	i.wantCalls(3, "three attempts")
}

func TestDuringAnOutageEveryInstanceServesTheLastKnownRate(t *testing.T) {
	i := start(t)
	i.get(i.ada+"/balance?in=EUR", 200)
	another := startOn(t, i.store, nil)
	another.rates.SetDown(true)
	another.get(i.ada+"/balance?in=EUR", 200).want(11280, "amountCents").want(true, "stale")
}

func TestTheBreakerOpensStopsCallsAndClosesAfterAGoodTrial(t *testing.T) {
	i := start(t)
	path := i.ada + "/balance?in=EUR"
	i.rates.SetDown(true)
	i.get(path, 503)
	i.get(path, 503)
	i.wantCalls(5, "the fifth failure opens the circuit")

	before := len(i.waits)
	i.get(path, 503)
	i.wantCalls(5, "an open circuit fails fast")
	if len(i.waits) != before {
		t.Error("an open circuit is not retried")
	}

	i.rates.SetDown(false)
	i.clock.advance(30 * time.Second)
	i.get(path, 200).want(false, "stale")
	i.wantCalls(6, "a good trial")
}

// SRE

func (i *instance) slo() statements.SloReport {
	i.t.Helper()
	var report statements.SloReport
	if err := json.Unmarshal(i.get("/slo", 200).Body.Bytes(), &report); err != nil {
		i.t.Fatal(err)
	}
	return report
}

func wantNear(t *testing.T, name string, got, want float64) {
	t.Helper()
	if math.Abs(got-want) > 1e-6 {
		t.Errorf("%s is %v, want %v", name, got, want)
	}
}

func TestServerFailuresBurnTheBudgetAndClientMistakesDoNot(t *testing.T) {
	i := start(t)
	i.slo()
	i.get(i.ada, 200)
	i.get(i.ada+"/entries", 200)
	i.get(i.bob, 404)
	i.get(i.ada+"/entries?sort=id", 400)
	send(t, i.api, "GET", i.ada, "").wantStatus(401)
	i.rates.SetDown(true)
	i.get(i.ada+"/balance?in=EUR", 503)

	report := i.slo()
	if report.Total != 6 || report.Good != 5 || !report.Paging {
		t.Errorf("report %+v, want 6 requests, 5 good, paging", report)
	}
	wantNear(t, "the availability", report.Availability, 5.0/6)
	wantNear(t, "the burn rate", report.BurnRate, 1.0/6/0.01)
	wantNear(t, "the remaining budget", report.BudgetRemaining, 1-1.0/6/0.01)
}

// brokenRates has a bug: it panics.
type brokenRates struct{}

func (brokenRates) Rate(context.Context, string, string) (statements.Rate, error) { panic("a bug") }

func TestAPanicIsABadRequest(t *testing.T) {
	i := startOn(t, start(t).store, brokenRates{})
	func() {
		defer func() {
			if recover() == nil {
				t.Error("the panic must go on to the server, which logs it")
			}
		}()
		i.get(i.ada+"/balance?in=EUR", 500)
	}()
	if report := i.slo(); report.Total != 1 || report.Good != 0 {
		t.Errorf("report %+v, want one bad request", report)
	}
}

func TestTheWindowSlidesAndASlowBurnDoesNotPage(t *testing.T) {
	i := start(t)
	for range 9 {
		i.get(i.ada, 200)
	}
	i.rates.SetDown(true)
	i.get(i.ada+"/balance?in=EUR", 503)
	report := i.slo()
	if report.Total != 10 || report.Paging {
		t.Errorf("report %+v, want 10 requests and no paging at a burn rate of 10", report)
	}
	wantNear(t, "the burn rate", report.BurnRate, 10)

	i.clock.advance(30 * time.Minute)
	i.get(i.ada, 200)
	i.clock.advance(30 * time.Minute)
	if report := i.slo(); report.Total != 1 {
		t.Errorf("%d requests, want 1: a request from an hour ago is out", report.Total)
	}
	i.clock.advance(30 * time.Minute)
	if got, want := i.slo(), (statements.SloReport{Availability: 1, BudgetRemaining: 1}); got != want {
		t.Errorf("report %+v, want %+v", got, want)
	}
}
