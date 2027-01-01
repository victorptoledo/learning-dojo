package exports

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"errors"
	"fmt"
	"net/http"
	"slices"
	"sync"
	"sync/atomic"
	"time"
)

// What the exports API works with: the clock, background jobs, partners, the exporter and the
// webhook client. Written for you.

// Ticker is the clock, which the tests can move forward. It tells the time in UTC.
type Ticker struct {
	mu  sync.Mutex
	now time.Time
}

func NewTicker() *Ticker {
	return &Ticker{now: time.Date(2026, time.June, 1, 9, 0, 0, 0, time.UTC)}
}

func (t *Ticker) Now() time.Time {
	t.mu.Lock()
	defer t.mu.Unlock()
	return t.now
}

func (t *Ticker) Advance(duration time.Duration) {
	t.mu.Lock()
	defer t.mu.Unlock()
	t.now = t.now.Add(duration)
}

type job struct {
	due  time.Time
	task func()
}

// BackgroundJobs is work that happens after the request has been answered. In a real service a
// worker pool would pick jobs up; here the tests call RunDue to let the background work run, and
// move the ticker forward to make delayed jobs due.
type BackgroundJobs struct {
	ticker *Ticker
	mu     sync.Mutex
	jobs   []job // by due time
}

func NewBackgroundJobs(ticker *Ticker) *BackgroundJobs {
	return &BackgroundJobs{ticker: ticker}
}

// Submit runs the task as soon as the workers get to it.
func (b *BackgroundJobs) Submit(task func()) { b.Schedule(0, task) }

// Schedule runs the task once this much time has passed on the ticker.
func (b *BackgroundJobs) Schedule(delay time.Duration, task func()) {
	b.mu.Lock()
	defer b.mu.Unlock()
	b.jobs = append(b.jobs, job{b.ticker.Now().Add(delay), task})
	slices.SortStableFunc(b.jobs, func(x, y job) int { return x.due.Compare(y.due) })
}

// RunDue runs every job that is due, earliest first, including the jobs they schedule that are
// already due, and returns how many ran.
func (b *BackgroundJobs) RunDue() int {
	ran := 0
	for task := b.takeDue(); task != nil; task = b.takeDue() {
		task()
		ran++
	}
	return ran
}

func (b *BackgroundJobs) takeDue() func() {
	b.mu.Lock()
	defer b.mu.Unlock()
	if len(b.jobs) == 0 || b.jobs[0].due.After(b.ticker.Now()) {
		return nil
	}
	task := b.jobs[0].task
	b.jobs = b.jobs[1:]
	return task
}

// Exporter builds the export file. In production it takes minutes, which is why it must not run
// inside a request; the tests count how often it runs. The invoices warehouse is offline, so every
// invoices export fails.
type Exporter struct {
	runs atomic.Int64
}

// Run builds the file for this export and returns where it can be downloaded.
func (e *Exporter) Run(exportID, dataset, format string) (url string, err error) {
	e.runs.Add(1)
	if dataset == "invoices" {
		return "", errors.New("the invoices warehouse is offline")
	}
	return fmt.Sprintf("https://files.dojo.example/exports/%s.%s", exportID, format), nil
}

func (e *Exporter) Runs() int64 { return e.runs.Load() }

// Partner is a partner, the scopes its key grants and the secret its webhooks are signed with.
type Partner struct {
	ID            string
	Scopes        []string
	WebhookSecret string
}

// Credentials is what a partner is given once, when it registers.
type Credentials struct {
	APIKey, WebhookSecret string
}

// Partners has the partners and their API keys. Only a SHA-256 hash of each key is kept, as a key
// store should. Two partners are seeded for trying the API by hand; the tests register their own.
type Partners struct {
	mu        sync.Mutex
	byKeyHash map[[sha256.Size]byte]Partner
}

func NewPartners() *Partners {
	p := &Partners{byKeyHash: map[[sha256.Size]byte]Partner{}}
	p.add("dk_test_acme_try_me_with_curl", "acme", []string{"exports:read", "exports:write"}, "acme webhook secret!")
	p.add("dk_test_globex_read_only_key", "globex", []string{"exports:read"}, "globex webhook secret")
	return p
}

// Register registers a partner with these scopes and returns its new key and webhook secret.
func (p *Partners) Register(partnerID string, scopes ...string) Credentials {
	key := "dk_test_" + rand.Text()
	return Credentials{key, p.add(key, partnerID, scopes, rand.Text())}
}

// Authenticate returns the partner this key belongs to.
func (p *Partners) Authenticate(apiKey string) (partner Partner, ok bool) {
	p.mu.Lock()
	defer p.mu.Unlock()
	partner, ok = p.byKeyHash[sha256.Sum256([]byte(apiKey))]
	return partner, ok
}

func (p *Partners) add(apiKey, id string, scopes []string, secret string) (webhookSecret string) {
	p.mu.Lock()
	defer p.mu.Unlock()
	webhookSecret = "whsec_" + base64.StdEncoding.EncodeToString([]byte(secret))
	p.byKeyHash[sha256.Sum256([]byte(apiKey))] = Partner{id, scopes, webhookSecret}
	return webhookSecret
}

// Delivery is one attempt to deliver a webhook, and the status the partner's endpoint answered.
type Delivery struct {
	PartnerID string
	Headers   http.Header
	Body      string
	Status    int
}

// WebhookSender is the outbound HTTP client that POSTs webhooks to each partner's registered
// endpoint. A fake: it records every delivery, and the tests can make an endpoint answer 503 for a
// while. Its zero value is ready to use.
type WebhookSender struct {
	mu         sync.Mutex
	deliveries []Delivery
	failures   map[string]int
}

// Deliver POSTs the body with these headers to the partner's endpoint and returns its status.
func (s *WebhookSender) Deliver(partnerID string, headers http.Header, body string) (status int) {
	s.mu.Lock()
	defer s.mu.Unlock()
	status = http.StatusNoContent
	if s.failures[partnerID] > 0 {
		s.failures[partnerID]--
		status = http.StatusServiceUnavailable
	}
	s.deliveries = append(s.deliveries, Delivery{partnerID, headers.Clone(), body, status})
	return status
}

// FailNext makes the partner's endpoint answer 503 to its next deliveries.
func (s *WebhookSender) FailNext(partnerID string, times int) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.failures = map[string]int{partnerID: times}
}

// DeliveriesTo returns every delivery attempt to this partner, in order.
func (s *WebhookSender) DeliveriesTo(partnerID string) []Delivery {
	s.mu.Lock()
	defer s.mu.Unlock()
	var found []Delivery
	for _, delivery := range s.deliveries {
		if delivery.PartnerID == partnerID {
			found = append(found, delivery)
		}
	}
	return found
}
