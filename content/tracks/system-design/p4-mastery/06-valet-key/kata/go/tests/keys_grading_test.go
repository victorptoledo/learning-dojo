package valet_test

import (
	"crypto/hmac"
	"crypto/sha256"
	"fmt"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/valet"
)

const secret = "0123456789abcdef0123456789abcdef"

type world struct {
	*valet.Keys
	t     *testing.T
	clock *fakeClock
}

func newWorld(t *testing.T) world {
	t.Helper()
	clock := newFakeClock()
	keys, err := valet.NewKeys([]byte(secret), clock.now)
	if err != nil {
		t.Fatalf("NewKeys failed: %v", err)
	}
	return world{keys, t, clock}
}

func (w world) issue(key string, permission valet.Permission, ttl time.Duration, limit int64) string {
	w.t.Helper()
	url, err := w.Issue(key, permission, ttl, limit)
	if err != nil {
		w.t.Fatalf("Issue(%q) failed: %v", key, err)
	}
	return url
}

func (w world) want(want valet.Check, url string, needed valet.Permission, size int64) {
	w.t.Helper()
	if got := w.Verify(url, needed, size); got != want {
		w.t.Errorf("Verify(%q, %q, %d) = %q, want %q", url, needed, size, got, want)
	}
}

func replace(url, from, to string) string { return strings.Replace(url, from, to, 1) }

func TestTheURLHasTheDocumentedShapeAndSignature(t *testing.T) {
	w := newWorld(t)
	exp := w.clock.now().Unix() + 300
	mac := hmac.New(sha256.New, []byte(secret))
	fmt.Fprintf(mac, "photos/2026/a.jpg\nread\n%d\n2048", exp)
	want := fmt.Sprintf("/objects/photos/2026/a.jpg?perm=read&exp=%d&max=2048&sig=%x", exp, mac.Sum(nil))
	if got := w.issue("photos/2026/a.jpg", valet.Read, 5*time.Minute, 2048); got != want {
		t.Errorf("Issue = %q, want %q", got, want)
	}
}

func TestAnyChangeToTheSignedFieldsBreaksTheSignature(t *testing.T) {
	w := newWorld(t)
	url := w.issue("uploads/cat.jpg", valet.Read, 10*time.Minute, 1000)
	w.want(valet.OK, url, valet.Read, 0)
	exp := w.clock.now().Unix() + 600
	w.want(valet.BadSignature, replace(url, "uploads/cat.jpg", "uploads/dog.jpg"), valet.Read, 0)
	w.want(valet.BadSignature, replace(url, "perm=read", "perm=write"), valet.Write, 0)
	w.want(valet.BadSignature, replace(url, fmt.Sprint(exp), fmt.Sprint(exp+86_400)), valet.Read, 0)
	w.want(valet.BadSignature, replace(url, "sig=", "sig=0"), valet.Read, 0)
	other, err := valet.NewKeys(make([]byte, 32), w.clock.now)
	if err != nil {
		t.Fatal(err)
	}
	if got := other.Verify(url, valet.Read, 0); got != valet.BadSignature {
		t.Errorf("Verify with another secret = %q", got)
	}
}

func TestTheKeyExpiresAtItsSecond(t *testing.T) {
	w := newWorld(t)
	url := w.issue("a.txt", valet.Read, 30*time.Second, 10)
	w.clock.advance(29 * time.Second)
	w.want(valet.OK, url, valet.Read, 1)
	w.clock.advance(time.Second)
	w.want(valet.Expired, url, valet.Read, 1)
}

func TestPermissionAndSizeAreEnforcedAfterTheSignatureAndExpiry(t *testing.T) {
	w := newWorld(t)
	url := w.issue("in/report.pdf", valet.Write, time.Minute, 100)
	w.want(valet.WrongPermission, url, valet.Read, 101)
	w.want(valet.OK, url, valet.Write, 100)
	w.want(valet.TooLarge, url, valet.Write, 101)
	w.clock.advance(2 * time.Minute)
	w.want(valet.Expired, url, valet.Read, 101)
}

func TestTheParametersMayComeInAnyOrder(t *testing.T) {
	w := newWorld(t)
	path, query, _ := strings.Cut(w.issue("a.txt", valet.Read, time.Minute, 10), "?")
	pairs := strings.Split(query, "&")
	slices.Reverse(pairs)
	w.want(valet.OK, path+"?"+strings.Join(pairs, "&"), valet.Read, 0)
}

func TestURLsThatDoNotParseAreMalformed(t *testing.T) {
	w := newWorld(t)
	url := w.issue("a.txt", valet.Read, time.Minute, 10)
	path, _, _ := strings.Cut(url, "?")
	for _, bad := range []string{
		"",
		path,
		url + "&max=10",
		url + "&debug=1",
		replace(url, "/objects/", "/files/"),
		replace(url, "&max=10", ""),
		replace(url, "max=10", "max=ten"),
		replace(url, "max=10", "max="),
		replace(url, "perm=read", "perm=admin"),
		replace(url, "/objects/a.txt", "/objects/../etc/passwd"),
	} {
		w.want(valet.Malformed, bad, valet.Read, 0)
	}
}

func TestIssueRefusesWideOrLongLivedKeys(t *testing.T) {
	w := newWorld(t)
	refuse := func(key string, ttl time.Duration, limit int64) {
		t.Helper()
		if url, err := w.Issue(key, valet.Read, ttl, limit); err == nil {
			t.Errorf("Issue(%q, %v, %d) gave %q", key, ttl, limit, url)
		}
	}
	refuse("a.txt", valet.MaxTTL+time.Second, 10)
	refuse("a.txt", 0, 10)
	refuse("a.txt", time.Minute, 0)
	for _, key := range []string{
		"", "../secret", "a/../b", "/abs", "a//b", "a b", "a?b", "a&sig=x", "a\n", strings.Repeat("a", 257),
	} {
		refuse(key, time.Minute, 10)
	}
	w.issue(strings.Repeat("a", 256), valet.Read, valet.MaxTTL, 10)
}

func TestTheSecretMustBeLongAndIsCopied(t *testing.T) {
	if _, err := valet.NewKeys(make([]byte, 31), time.Now); err == nil {
		t.Error("a secret of 31 bytes was accepted")
	}
	w := newWorld(t)
	own := []byte(secret)
	keys, err := valet.NewKeys(own, w.clock.now)
	if err != nil {
		t.Fatal(err)
	}
	own[0] = 'X'
	if got := keys.Verify(w.issue("a.txt", valet.Read, time.Minute, 10), valet.Read, 0); got != valet.OK {
		t.Errorf("Verify = %q after the caller changed its slice", got)
	}
}
