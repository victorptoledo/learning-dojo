package exports_test

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"net/http"
	"reflect"
	"strings"
	"testing"
	"time"

	"dojo/exports"
)

const (
	orders   = `{"dataset": "orders", "format": "csv"}`
	invoices = `{"dataset": "invoices", "format": "ndjson"}`
	missing  = "/exports/exp_0"
)

type service struct {
	t        *testing.T
	ticker   *exports.Ticker
	jobs     *exports.BackgroundJobs
	partners *exports.Partners
	exporter *exports.Exporter
	sender   *exports.WebhookSender
	api      http.Handler
}

func newService(t *testing.T) service {
	ticker, partners := exports.NewTicker(), exports.NewPartners()
	jobs, exporter, sender := exports.NewBackgroundJobs(ticker), &exports.Exporter{}, &exports.WebhookSender{}
	return service{t, ticker, jobs, partners, exporter, sender, exports.NewHandler(partners, exporter, jobs, sender, ticker)}
}

func (s service) after(duration time.Duration) {
	s.ticker.Advance(duration)
	s.jobs.RunDue()
}

func (s service) wantRuns(want int64) {
	s.t.Helper()
	if got := s.exporter.Runs(); got != want {
		s.t.Errorf("the exporter ran %d times, want %d", got, want)
	}
}

type partner struct {
	service
	id          string
	credentials exports.Credentials
}

func (s service) partner(id string, scopes ...string) partner {
	return partner{s, id, s.partners.Register(id, scopes...)}
}

func (s service) acme() partner { return s.partner("acme-test", "exports:read", "exports:write") }

func (p partner) get(target string) answer {
	p.t.Helper()
	return send(p.t, p.api, "GET", target, "", "Authorization", "Bearer "+p.credentials.APIKey)
}

func (p partner) post(body string) answer {
	p.t.Helper()
	return send(p.t, p.api, "POST", "/exports", body, "Authorization", "Bearer "+p.credentials.APIKey)
}

func (p partner) started(body string) string {
	p.t.Helper()
	id, _ := p.post(body).wantStatus(202).at("id").(string)
	return id
}

// deliveries returns the deliveries to the partner, and checks how many there are.
func (p partner) deliveries(want int) []exports.Delivery {
	p.t.Helper()
	deliveries := p.sender.DeliveriesTo(p.id)
	if len(deliveries) != want {
		p.t.Fatalf("%d deliveries, want %d", len(deliveries), want)
	}
	return deliveries
}

func (a answer) wantProblem(status int, kind string) answer {
	a.t.Helper()
	a.wantStatus(status).wantHeader("Content-Type", "application/problem+json")
	return a.want("https://api.dojo.example/problems/"+kind, "type").want(status, "status")
}

func (a answer) wantBudget(tokens, seconds int) answer {
	a.t.Helper()
	a.wantHeader("RateLimit-Policy", `"default";q=10;w=10`)
	return a.wantHeader("RateLimit", fmt.Sprintf(`"default";r=%d;t=%d`, tokens, seconds))
}

// Who is calling

func TestAKeyInTheQueryStringIsRefusedEvenAValidOne(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	send(t, s.api, "POST", "/exports?apiKey="+acme.credentials.APIKey, orders).wantProblem(400, "key-in-query")
	acme.get("/exports/exp_1?apiKey="+acme.credentials.APIKey).wantProblem(400, "key-in-query")
}

func TestAMissingMalformedOrUnknownKeyIs401WithABearerChallenge(t *testing.T) {
	s := newService(t)
	for _, authorization := range []string{"", "Basic YWRtaW46YWRtaW4=", "Bearer dk_test_not_a_key"} {
		for _, answer := range []answer{
			send(t, s.api, "GET", "/exports/exp_1", "", "Authorization", authorization),
			send(t, s.api, "POST", "/exports", orders, "Authorization", authorization),
		} {
			answer.wantProblem(401, "unauthorized").wantHeader("RateLimit", "")
			answer.wantHeader("WWW-Authenticate", `Bearer error="invalid_token"`)
		}
	}
}

func TestAKeyWithoutTheScopeIs403NamingTheScope(t *testing.T) {
	s := newService(t)
	s.partner("reader", "exports:read").post(orders).wantProblem(403, "insufficient-scope").
		wantHeader("WWW-Authenticate", `Bearer error="insufficient_scope", scope="exports:write"`)
	s.partner("writer", "exports:write").get("/exports/exp_1").wantProblem(403, "insufficient-scope").
		wantHeader("WWW-Authenticate", `Bearer error="insufficient_scope", scope="exports:read"`)
}

// Long-running operations

func TestAnExportIsAcceptedAtOnceAndRunsInTheBackground(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	accepted := acme.post(orders).wantStatus(202).wantHeader("Retry-After", "5")
	id, _ := accepted.at("id").(string)
	running := map[string]any{"id": id, "dataset": "orders", "format": "csv", "status": "RUNNING"}
	accepted.want(running)
	if location := accepted.Header().Get("Location"); id == "" || !strings.HasSuffix(location, "/exports/"+id) {
		t.Errorf("Location: %q for the export %q", location, id)
	}
	s.wantRuns(0) // the export must not run inside the request
	acme.get("/exports/"+id).wantStatus(200).wantHeader("Retry-After", "5").want(running)

	s.jobs.RunDue()
	s.wantRuns(1)
	acme.get("/exports/"+id).wantStatus(200).wantHeader("Retry-After", "").want(map[string]any{
		"id": id, "dataset": "orders", "format": "csv", "status": "SUCCEEDED",
		"resultUrl": "https://files.dojo.example/exports/" + id + ".csv",
	})
}

func TestAFailedExportSaysWhyAsAProblem(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	id := acme.started(invoices)
	s.jobs.RunDue()
	acme.get("/exports/" + id).wantStatus(200).want(map[string]any{
		"id": id, "dataset": "invoices", "format": "ndjson", "status": "FAILED",
		"error": map[string]any{
			"type":   "https://api.dojo.example/problems/export-failed",
			"title":  "Export failed",
			"detail": "the invoices warehouse is offline",
		},
	})
}

func TestAnInvalidRequestIsA400ProblemAndStartsNothing(t *testing.T) {
	for _, body := range []string{
		`{"dataset": "orders", "format": "xlsx"}`, `{"dataset": "users", "format": "csv"}`, `{"dataset": "orders"}`, "not json",
	} {
		s := newService(t)
		acme := s.acme()
		acme.post(body).wantStatus(400).wantHeader("Content-Type", "application/problem+json").wantBudget(9, 1)
		s.jobs.RunDue()
		s.wantRuns(0)
		acme.deliveries(0)
	}
}

func TestAnotherPartnersExportIsAsUnknownAsAMissingOne(t *testing.T) {
	s := newService(t)
	acme, other := s.acme(), s.partner("other", "exports:read")
	target := "/exports/" + acme.started(orders)
	for _, target := range []string{target, "/exports/exp_999999"} {
		other.get(target).wantProblem(404, "export-not-found").want("Export not found", "title").want(nil, "dataset")
	}
	acme.get(target).wantStatus(200)
}

// Rate limiting

func TestEveryAnswerTellsTheClientItsBudgetAndABurstEndsIn429(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	for used := 1; used <= 10; used++ {
		acme.get(missing).wantProblem(404, "export-not-found").wantBudget(10-used, used)
	}
	acme.get(missing).wantProblem(429, "rate-limited").wantBudget(0, 10).wantHeader("Retry-After", "1")

	s.ticker.Advance(time.Second)
	acme.get(missing).wantProblem(404, "export-not-found").wantBudget(0, 10)
	acme.get(missing).wantProblem(429, "rate-limited")

	s.ticker.Advance(3500 * time.Millisecond)
	acme.get(missing).wantProblem(404, "export-not-found").wantBudget(2, 8)
}

func TestTheRetryAfterOfA429IsTheTimeUntilTheNextToken(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	for range 10 {
		acme.get(missing)
	}
	s.ticker.Advance(200 * time.Millisecond)
	acme.get(missing).wantProblem(429, "rate-limited").wantHeader("Retry-After", "1")
	s.ticker.Advance(10 * time.Second)
	acme.get(missing).wantBudget(9, 1)
}

func TestEachPartnerHasItsOwnBucketAndItIsCheckedBeforeTheScope(t *testing.T) {
	s := newService(t)
	busy, fresh := s.partner("busy", "exports:read"), s.partner("fresh", "exports:read")
	for range 10 {
		busy.get(missing)
	}
	busy.get(missing).wantProblem(429, "rate-limited")
	busy.post(orders).wantProblem(429, "rate-limited")
	fresh.post(orders).wantProblem(403, "insufficient-scope").wantBudget(9, 1)
	fresh.get(missing).wantBudget(8, 2)
}

// Webhooks

// eventOf returns the event of a delivery, after checking its headers and its signature.
func (p partner) eventOf(delivery exports.Delivery) map[string]any {
	p.t.Helper()
	var event map[string]any
	if err := json.Unmarshal([]byte(delivery.Body), &event); err != nil {
		p.t.Fatalf("the webhook is not JSON: %v: %s", err, delivery.Body)
	}
	id := delivery.Headers.Get("webhook-id")
	if id == "" || id != event["id"] {
		p.t.Errorf("webhook-id is %q, and the event is %s", id, delivery.Body)
	}
	if got := delivery.Headers.Get("content-type"); !strings.HasPrefix(got, "application/json") {
		p.t.Errorf("content-type: %q", got)
	}
	key, err := base64.StdEncoding.DecodeString(strings.TrimPrefix(p.credentials.WebhookSecret, "whsec_"))
	if err != nil {
		p.t.Fatal(err)
	}
	mac := hmac.New(sha256.New, key)
	fmt.Fprintf(mac, "%s.%s.%s", id, delivery.Headers.Get("webhook-timestamp"), delivery.Body)
	want := "v1," + base64.StdEncoding.EncodeToString(mac.Sum(nil))
	if got := delivery.Headers.Get("webhook-signature"); got != want {
		p.t.Errorf("webhook-signature: %q, want %q", got, want)
	}
	return event
}

func wantSentAt(t *testing.T, delivery exports.Delivery, want time.Time) {
	t.Helper()
	if got := delivery.Headers.Get("webhook-timestamp"); got != fmt.Sprint(want.Unix()) {
		t.Errorf("webhook-timestamp: %q, want %d", got, want.Unix())
	}
}

func TestAFinishedExportIsAnnouncedByASignedWebhook(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	id := acme.started(orders)
	acme.deliveries(0) // nothing is sent before the export finishes
	s.after(90 * time.Second)
	delivery := acme.deliveries(1)[0]
	event := acme.eventOf(delivery)
	wantSentAt(t, delivery, s.ticker.Now())
	if event["type"] != "export.succeeded" || event["createdAt"] != "2026-06-01T09:01:30Z" {
		t.Errorf("the event is %v", event)
	}
	want := map[string]any{
		"exportId": id, "status": "SUCCEEDED", "resultUrl": "https://files.dojo.example/exports/" + id + ".csv",
	}
	if !reflect.DeepEqual(event["data"], want) {
		t.Errorf("the data is %v, want %v", event["data"], want)
	}
}

func TestAFailedExportIsAnnouncedToo(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	id := acme.started(invoices)
	s.jobs.RunDue()
	event := acme.eventOf(acme.deliveries(1)[0])
	data, _ := event["data"].(map[string]any)
	if event["type"] != "export.failed" || data["exportId"] != id || data["status"] != "FAILED" {
		t.Errorf("the event is %v", event)
	}
}

func TestEveryEventHasItsOwnID(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	acme.started(orders)
	acme.started(`{"dataset": "customers", "format": "ndjson"}`)
	s.jobs.RunDue()
	deliveries := acme.deliveries(2)
	if acme.eventOf(deliveries[0])["id"] == acme.eventOf(deliveries[1])["id"] {
		t.Error("both events have the same id")
	}
}

func TestAFailedDeliveryIsRetriedAfter10Then20SecondsWithTheSameID(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	s.sender.FailNext(acme.id, 2)
	acme.started(orders)
	start := s.ticker.Now()
	s.jobs.RunDue()
	for _, step := range []struct {
		wait  time.Duration
		count int
	}{{9 * time.Second, 1}, {time.Second, 2}, {19 * time.Second, 2}, {time.Second, 3}, {time.Hour, 3}} {
		s.after(step.wait)
		acme.deliveries(step.count)
	}
	deliveries := acme.deliveries(3)
	for i, offset := range []time.Duration{0, 10 * time.Second, 30 * time.Second} {
		acme.eventOf(deliveries[i])
		wantSentAt(t, deliveries[i], start.Add(offset))
		if deliveries[i].Body != deliveries[0].Body {
			t.Errorf("the retry sends %s, want %s", deliveries[i].Body, deliveries[0].Body)
		}
	}
}

func TestDeliveryGivesUpAfterFiveAttempts(t *testing.T) {
	s := newService(t)
	acme := s.acme()
	s.sender.FailNext(acme.id, 1000)
	acme.started(orders)
	s.jobs.RunDue()
	for i, wait := range []time.Duration{10 * time.Second, 20 * time.Second, 40 * time.Second, 80 * time.Second} {
		s.after(wait)
		acme.deliveries(i + 2)
	}
	s.after(6 * time.Hour)
	acme.deliveries(5)
}
