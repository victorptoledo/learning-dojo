package exports

import (
	"fmt"
	"net/http"
	"slices"
	"strconv"
	"strings"
	"sync"
	"time"
)

const (
	capacity = 10
	full     = capacity * 1000
)

// decision is the outcome of one request. Tokens are counted in thousandths, so that time in
// milliseconds refills them exactly.
type decision struct {
	allowed bool
	left    int64
}

func (d decision) header() string {
	return fmt.Sprintf(`"default";r=%d;t=%d`, d.left/1000, ceilSeconds(full-d.left))
}

func (d decision) retryAfter() int64 { return max(1, ceilSeconds(1000-d.left)) }

func ceilSeconds(thousandths int64) int64 { return (thousandths + 999) / 1000 }

type bucket struct {
	left int64
	at   time.Time
}

// rateLimiter is a token bucket per partner: 10 tokens, refilled continuously at one per second.
type rateLimiter struct {
	ticker  *Ticker
	mu      sync.Mutex
	buckets map[string]bucket
}

func newRateLimiter(ticker *Ticker) *rateLimiter {
	return &rateLimiter{ticker: ticker, buckets: map[string]bucket{}}
}

func (l *rateLimiter) take(partnerID string) decision {
	l.mu.Lock()
	defer l.mu.Unlock()
	now := l.ticker.Now()
	known, ok := l.buckets[partnerID]
	if !ok {
		known = bucket{full, now}
	}
	left := min(full, known.left+now.Sub(known.at).Milliseconds())
	allowed := left >= 1000
	if allowed {
		left -= 1000
	}
	l.buckets[partnerID] = bucket{left, now}
	return decision{allowed, left}
}

type partnerAccess struct {
	partners *Partners
	limiter  *rateLimiter
}

// partnerHandler is a handler that knows who is calling, and may fail before it writes anything.
type partnerHandler func(http.ResponseWriter, *http.Request, Partner) error

// guard checks the key, the rate limit and the scope, in that order, before the handler runs.
func (a partnerAccess) guard(scope string, next partnerHandler) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		partner, err := a.admit(w, r, scope)
		if err == nil {
			err = next(w, r, partner)
		}
		if err != nil {
			writeError(w, err)
		}
	}
}

func (a partnerAccess) admit(w http.ResponseWriter, r *http.Request, scope string) (Partner, error) {
	if r.URL.Query().Has("apiKey") {
		return Partner{}, problemError{
			status: http.StatusBadRequest, kind: "key-in-query", title: "API key in the query string",
			detail: "send the API key in the Authorization header, never in the URL",
		}
	}
	key, _ := strings.CutPrefix(r.Header.Get("Authorization"), "Bearer ")
	partner, ok := a.partners.Authenticate(key)
	if !ok {
		return Partner{}, problemError{
			http.StatusUnauthorized, "unauthorized", "Unauthorized",
			"a valid API key is required: Authorization: Bearer <key>",
			[2]string{"WWW-Authenticate", `Bearer error="invalid_token"`},
		}
	}
	decision := a.limiter.take(partner.ID)
	w.Header().Set("RateLimit-Policy", fmt.Sprintf(`"default";q=%d;w=%d`, capacity, capacity))
	w.Header().Set("RateLimit", decision.header())
	if !decision.allowed {
		return Partner{}, problemError{
			http.StatusTooManyRequests, "rate-limited", "Too many requests",
			"this API key may send 10 requests in a burst, refilled at one per second",
			[2]string{"Retry-After", strconv.FormatInt(decision.retryAfter(), 10)},
		}
	}
	if !slices.Contains(partner.Scopes, scope) {
		return Partner{}, problemError{
			http.StatusForbidden, "insufficient-scope", "Insufficient scope", "this API key needs the scope " + scope,
			[2]string{"WWW-Authenticate", fmt.Sprintf(`Bearer error="insufficient_scope", scope="%s"`, scope)},
		}
	}
	return partner, nil
}
