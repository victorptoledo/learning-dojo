package billing_test

import (
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"net/http"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"sync"
	"testing"
	"time"

	"dojo/billing"
)

type service struct {
	t       *testing.T
	ticker  *billing.Ticker
	tenants *billing.Tenants
	store   *billing.InvoiceStore
	gateway *billing.PaymentGateway
	api     http.Handler
}

func newService(t *testing.T) service {
	ticker, tenants, gateway := billing.NewTicker(), billing.NewTenants(), &billing.PaymentGateway{}
	store := billing.NewInvoiceStore(ticker)
	return service{t, ticker, tenants, store, gateway, billing.NewHandler(tenants, store, gateway)}
}

func (s service) wantCharges(want int64) {
	s.t.Helper()
	if got := s.gateway.Charges(); got != want {
		s.t.Errorf("%d charges, want %d", got, want)
	}
}

type tenant struct {
	service
	id, authorization string
}

func (s service) tenant(id string) tenant {
	return tenant{s, id, "Bearer " + s.tenants.Register(id)}
}

func (c tenant) invoice(cents int64) int64 {
	return c.store.Add(c.id, "Customer of "+c.id, cents, "EUR", "2026-09-30").ID
}

func (c tenant) invoices(count int) (ids []int64) {
	for range count {
		ids = append(ids, c.invoice(1000))
	}
	return ids
}

func (c tenant) get(target string) answer {
	c.t.Helper()
	return send(c.t, c.api, "GET", target, "", "Authorization", c.authorization)
}

func (c tenant) invoiceStatus(id int64) any {
	c.t.Helper()
	return c.get(fmt.Sprintf("/invoices/%d", id)).wantStatus(200).at("status")
}

func (c tenant) create(body string) answer {
	c.t.Helper()
	return send(c.t, c.api, "POST", "/invoices", body, "Authorization", c.authorization)
}

func (c tenant) pay(id, cents int64, key string) answer {
	c.t.Helper()
	target, body := fmt.Sprintf("/invoices/%d/payments", id), fmt.Sprintf(`{"amountCents": %d}`, cents)
	return send(c.t, c.api, "POST", target, body, "Authorization", c.authorization, "Idempotency-Key", key)
}

func (a answer) wantProblem(status int, kind string) answer {
	a.t.Helper()
	a.wantStatus(status).wantHeader("Content-Type", "application/problem+json")
	return a.want("https://api.dojo.example/problems/"+kind, "type").want(status, "status")
}

// ids returns the IDs of the invoices on a page.
func (a answer) ids() (ids []int64) {
	a.t.Helper()
	data, ok := a.wantStatus(200).at("data").([]any)
	if !ok {
		a.t.Fatalf("there is no data: %s", a.Body)
	}
	for _, invoice := range data {
		id, _ := invoice.(map[string]any)["id"].(float64)
		ids = append(ids, int64(id))
	}
	return ids
}

func wantIDs(t *testing.T, got, want []int64) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Errorf("the page has invoices %v, want %v", got, want)
	}
}

// INC-1: the accidental breaking change, and money and time

func TestInc1AnInvoiceIsBackInTheV1Shape(t *testing.T) {
	s := newService(t)
	acme := s.tenant("acme")
	s.ticker.Advance(200*24*time.Hour + 5*time.Minute) // winter time in Lisbon
	id := acme.invoice(12_345)
	acme.get(fmt.Sprintf("/invoices/%d", id)).wantStatus(200).want(map[string]any{
		"id": float64(id), "customer": "Customer of acme", "amountCents": 12345.0, "currency": "EUR",
		"status": "OPEN", "dueDate": "2026-09-30", "issuedAt": "2026-12-18T09:05:00Z",
	})
}

func TestInc1AmountsInCentsSurviveWithoutRounding(t *testing.T) {
	s := newService(t)
	acme := s.tenant("acme")
	for _, cents := range []int64{1, 29, 1005, 99_999_999_999} {
		answer := acme.create(fmt.Sprintf(
			`{"customer": "Ada Ltd", "amountCents": %d, "currency": "EUR", "dueDate": "2026-12-31"}`, cents))
		answer.wantStatus(201).want(float64(cents), "amountCents").want("2026-12-31", "dueDate")
		id, _ := answer.at("id").(float64)
		if location := answer.Header().Get("Location"); !strings.HasSuffix(location, fmt.Sprintf("/invoices/%.0f", id)) {
			t.Errorf("Location: %q", location)
		}
		if invoice, _ := s.store.Find(int64(id)); invoice.AmountCents != cents {
			t.Errorf("%d cents stored, want %d", invoice.AmountCents, cents)
		}
	}
}

func TestInc1AnInvalidInvoiceIsA400Problem(t *testing.T) {
	acme := newService(t).tenant("acme")
	for _, body := range []string{
		`{"customer": "Ada Ltd", "amount": 12.30, "currency": "EUR", "dueDate": "2026-12-31"}`,
		`{"customer": "Ada Ltd", "amountCents": 12.5, "currency": "EUR", "dueDate": "2026-12-31"}`,
		`{"customer": "Ada Ltd", "amountCents": 0, "currency": "EUR", "dueDate": "2026-12-31"}`,
		`{"customer": " ", "amountCents": 1990, "currency": "EUR", "dueDate": "2026-12-31"}`,
		`{"customer": "Ada Ltd", "amountCents": 1990, "currency": "euro", "dueDate": "2026-12-31"}`,
		`{"customer": "Ada Ltd", "amountCents": 1990, "currency": "EUR"}`,
		`{"customer": "Ada Ltd", "amountCents": 1990, "currency": "EUR", "dueDate": "2026-02-30"}`,
	} {
		acme.create(body).wantStatus(400).wantHeader("Content-Type", "application/problem+json")
	}
}

func TestInc1TheSourcesUseExactTypes(t *testing.T) {
	files, err := filepath.Glob("*.go")
	if err != nil || len(files) == 0 {
		t.Fatalf("cannot read the sources: %v", err)
	}
	for _, name := range files {
		if strings.HasSuffix(name, "_test.go") {
			continue
		}
		file, err := parser.ParseFile(token.NewFileSet(), name, nil, 0)
		if err != nil {
			t.Fatal(err)
		}
		ast.Inspect(file, func(node ast.Node) bool {
			if name, ok := node.(*ast.Ident); ok && (name.Name == "float32" || name.Name == "float64") {
				t.Errorf("%s in %s: money is an int64 of cents", name.Name, file.Name)
			}
			return true
		})
	}
}

// INC-2: the unbounded list

func TestInc2TheListHasADefaultPageSizeAndANextLink(t *testing.T) {
	acme := newService(t).tenant("acme")
	ids := acme.invoices(120)
	first := acme.get("/invoices")
	wantIDs(t, first.ids(), ids[:50])
	cursor, _ := first.at("nextCursor").(string)
	if cursor == "" || regexp.MustCompile(`^\d+$`).MatchString(cursor) {
		t.Fatalf("the next cursor is %q, want an opaque string", cursor)
	}
	link := regexp.MustCompile(`^<(.*)>; rel="next"$`).FindStringSubmatch(first.Header().Get("Link"))
	if link == nil || !strings.Contains(link[1], "cursor="+cursor) {
		t.Fatalf("Link: %q", first.Header().Get("Link"))
	}
	wantIDs(t, acme.get(link[1]).ids(), ids[50:100])
	everything := acme.get("/invoices?limit=200").wantHeader("Link", "")
	wantIDs(t, everything.ids(), ids)
	everything.want(nil, "nextCursor")
}

func TestInc2ThePageSizeIsBounded(t *testing.T) {
	acme := newService(t).tenant("acme")
	for _, limit := range []string{"0", "201", "100000", "-5", "many"} {
		acme.get("/invoices?limit="+limit).wantProblem(400, "invalid-parameter")
	}
	acme.get("/invoices?limit=1").wantStatus(200)
}

func TestInc2CursorsWalkEveryInvoiceOnceWhileNewOnesArrive(t *testing.T) {
	acme := newService(t).tenant("acme")
	want := acme.invoices(95)
	var seen []int64
	target := "/invoices?limit=40"
	for range 20 {
		page := acme.get(target)
		seen = append(seen, page.ids()...)
		cursor, ok := page.at("nextCursor").(string)
		if !ok {
			break
		}
		target = "/invoices?limit=40&cursor=" + cursor
		want = append(want, acme.invoices(3)...)
	}
	wantIDs(t, seen, want)
}

func TestInc2ACursorFromSomewhereElseIsRefused(t *testing.T) {
	acme := newService(t).tenant("acme")
	for _, cursor := range []string{"not-a-cursor", "42", "djE6LTU", "%C3%A9"} {
		acme.get("/invoices?cursor="+cursor).wantProblem(400, "invalid-cursor")
	}
}

// INC-3: the leaky 500

func TestInc3AnUnexpectedErrorIsA500ProblemThatRevealsNothing(t *testing.T) {
	s := newService(t)
	acme := s.tenant("acme")
	s.gateway.BreakNext()
	answer := acme.pay(acme.invoice(1000), 1000, "key-1").wantProblem(500, "internal-error")
	for _, secret := range []string{"postgres", "10.0.3.7", "billing_rw", "goroutine", ".go"} {
		if strings.Contains(answer.Body.String(), secret) {
			t.Errorf("the 500 reveals %q: %s", secret, answer.Body)
		}
	}
	if instance, _ := answer.at("instance").(string); instance == "" {
		t.Error("there is no instance, an ID that support can find in the logs")
	}
}

// INC-4: broken object-level authorisation

func TestInc4ATenantSeesAndPaysOnlyItsOwnInvoices(t *testing.T) {
	s := newService(t)
	acme, other := s.tenant("acme"), s.tenant("other")
	id := acme.invoice(4200)
	foreign := other.get(fmt.Sprintf("/invoices/%d", id)).wantProblem(404, "invoice-not-found")
	foreign.want("Invoice not found", "title")
	other.get("/invoices/999999999").wantProblem(404, "invoice-not-found").want("Invoice not found", "title")
	if strings.Contains(foreign.Body.String(), "acme") {
		t.Errorf("the 404 reveals the owner: %s", foreign.Body)
	}
	other.pay(id, 4200, "key-1").wantProblem(404, "invoice-not-found")
	s.wantCharges(0)
	if status := acme.invoiceStatus(id); status != "OPEN" {
		t.Errorf("the invoice is %v, want OPEN", status)
	}
	wantIDs(t, other.get("/invoices").ids(), nil)
}

// INC-5: duplicate charges

func TestInc5APaymentNeedsAnIdempotencyKey(t *testing.T) {
	s := newService(t)
	acme := s.tenant("acme")
	id := acme.invoice(1000)
	acme.pay(id, 1000, "").wantProblem(400, "idempotency-key-missing")
	acme.pay(id, 1000, " ").wantProblem(400, "idempotency-key-missing")
	s.wantCharges(0)
}

func TestInc5ARetryWithTheSameKeyReplaysThePayment(t *testing.T) {
	s := newService(t)
	acme := s.tenant("acme")
	id := acme.invoice(2500)
	first := acme.pay(id, 2500, "key-1").wantStatus(201).wantHeader("Idempotent-Replayed", "")
	first.want(float64(id), "invoiceId").want(2500, "amountCents").want("EUR", "currency").want("ch_1", "chargeId")
	if first.Header().Get("Location") == "" || first.at("id") == nil {
		t.Errorf("there is no Location or no id: %s", first.Body)
	}
	again := acme.pay(id, 2500, "key-1").wantStatus(201).wantHeader("Idempotent-Replayed", "true")
	again.want(first.json())
	s.wantCharges(1)
	if status := acme.invoiceStatus(id); status != "PAID" {
		t.Errorf("the invoice is %v, want PAID", status)
	}
}

func TestInc5APaidInvoiceIsNotChargedAgainAndKeysAreNotReused(t *testing.T) {
	s := newService(t)
	acme := s.tenant("acme")
	id, another := acme.invoice(3000), acme.invoice(3000)
	acme.pay(id, 3000, "used").wantStatus(201)
	acme.pay(id, 3000, "new-1").wantProblem(409, "invoice-already-paid")
	acme.pay(another, 3000, "used").wantProblem(422, "idempotency-key-reused")
	acme.pay(id, 2999, "used").wantProblem(422, "idempotency-key-reused")
	acme.pay(another, 2999, "new-2").wantProblem(422, "amount-mismatch")
	s.wantCharges(1)
}

func TestInc5KeysBelongToOneTenant(t *testing.T) {
	s := newService(t)
	acme, other := s.tenant("acme"), s.tenant("other")
	acme.pay(acme.invoice(1000), 1000, "key-1").wantStatus(201)
	other.pay(other.invoice(1000), 1000, "key-1").wantStatus(201).wantHeader("Idempotent-Replayed", "")
	s.wantCharges(2)
}

func TestInc5OverlappingRequestsChargeAnInvoiceOnce(t *testing.T) {
	for _, test := range []struct {
		keys     []string
		statuses []int
	}{
		{[]string{"same", "same", "same", "same"}, []int{201, 201, 201, 201}},
		{[]string{"one", "two"}, []int{201, 409}},
	} {
		s := newService(t)
		acme := s.tenant("acme")
		id := acme.invoice(1000)
		statuses := make([]int, len(test.keys))
		var requests sync.WaitGroup
		for i, key := range test.keys {
			requests.Go(func() { statuses[i] = acme.pay(id, 1000, key).Code })
		}
		requests.Wait()
		slices.Sort(statuses)
		if !slices.Equal(statuses, test.statuses) {
			t.Errorf("the statuses are %v, want %v", statuses, test.statuses)
		}
		s.wantCharges(1)
	}
}

// INC-6: the retry storm

func TestInc6AnOutageIsA503WithRetryAfterAndTheKeyStaysUsable(t *testing.T) {
	s := newService(t)
	acme := s.tenant("acme")
	id := acme.invoice(1000)
	s.gateway.FailNext()
	acme.pay(id, 1000, "key-1").wantProblem(503, "payment-provider-unavailable").wantHeader("Retry-After", "30")
	if status := acme.invoiceStatus(id); status != "OPEN" {
		t.Errorf("the invoice is %v, want OPEN", status)
	}
	acme.pay(id, 1000, "key-1").wantStatus(201).wantHeader("Idempotent-Replayed", "")
	s.wantCharges(1)
}

func TestInc6AfterA500TheKeyStaysUsableToo(t *testing.T) {
	s := newService(t)
	acme := s.tenant("acme")
	id := acme.invoice(1000)
	s.gateway.BreakNext()
	acme.pay(id, 1000, "key-1").wantStatus(500)
	acme.pay(id, 1000, "key-1").wantStatus(201)
}

func TestAuthenticationStillWorks(t *testing.T) {
	s := newService(t)
	answer := send(t, s.api, "GET", "/invoices", "").wantProblem(401, "unauthorized")
	if challenge := answer.Header().Get("WWW-Authenticate"); !strings.HasPrefix(challenge, "Bearer") {
		t.Errorf("WWW-Authenticate: %q", challenge)
	}
}
