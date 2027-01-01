package billing

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"errors"
	"net/http"
	"strings"
	"sync"
)

// Tenants has the companies that bill their customers through this API, and their API keys, stored
// as SHA-256 hashes. Written for you. Two are seeded for trying the API by hand; the tests register
// their own.
type Tenants struct {
	mu              sync.Mutex
	tenantByKeyHash map[[sha256.Size]byte]string
}

func NewTenants() *Tenants {
	return &Tenants{tenantByKeyHash: map[[sha256.Size]byte]string{
		sha256.Sum256([]byte("bk_test_northwind_try_me")): "northwind",
		sha256.Sum256([]byte("bk_test_contoso_try_me")):   "contoso",
	}}
}

// Register registers a tenant and returns its new API key.
func (t *Tenants) Register(tenant string) string {
	t.mu.Lock()
	defer t.mu.Unlock()
	key := "bk_test_" + rand.Text()
	t.tenantByKeyHash[sha256.Sum256([]byte(key))] = tenant
	return key
}

// Authenticate returns the tenant this key belongs to.
func (t *Tenants) Authenticate(key string) (tenant string, ok bool) {
	t.mu.Lock()
	defer t.mu.Unlock()
	tenant, ok = t.tenantByKeyHash[sha256.Sum256([]byte(key))]
	return tenant, ok
}

// ErrUnauthorized means that the key is missing or unknown.
var ErrUnauthorized = errors.New("a valid API key is required: Authorization: Bearer <key>")

type tenantKey struct{}

// Authenticated lets only requests with "Authorization: Bearer <key>" through. It is correct.
func Authenticated(tenants *Tenants, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		key, _ := strings.CutPrefix(r.Header.Get("Authorization"), "Bearer ")
		tenant, ok := tenants.Authenticate(key)
		if !ok {
			writeError(w, r, ErrUnauthorized)
			return
		}
		next.ServeHTTP(w, r.WithContext(context.WithValue(r.Context(), tenantKey{}, tenant)))
	})
}

// tenantOf returns the tenant of the request.
func tenantOf(r *http.Request) string {
	tenant, _ := r.Context().Value(tenantKey{}).(string)
	return tenant
}
