package valet_test

import (
	"crypto/sha256"
	"fmt"
	"strings"
	"testing"

	"dojo/valet"
)

func newClaims(t *testing.T) (*valet.ClaimCheck, *valet.MemoryStore) {
	t.Helper()
	store := valet.NewMemoryStore()
	claims, err := valet.NewClaimCheck(store, 8)
	if err != nil {
		t.Fatalf("NewClaimCheck failed: %v", err)
	}
	return claims, store
}

func wantPayload(t *testing.T, claims *valet.ClaimCheck, envelope valet.Envelope, want string) []byte {
	t.Helper()
	got, err := claims.Unwrap(envelope)
	if err != nil || string(got) != want {
		t.Fatalf("Unwrap = %q, %v; want %q", got, err, want)
	}
	return got
}

func TestUpToTheLimitThePayloadTravelsInline(t *testing.T) {
	claims, store := newClaims(t)
	envelope := claims.Wrap([]byte("12345678"))
	if envelope.Claim != "" || string(envelope.Inline) != "12345678" {
		t.Errorf("Wrap = %+v, want the payload inline", envelope)
	}
	wantPayload(t, claims, envelope, "12345678")
	if store.Puts != 0 {
		t.Errorf("%d writes to the store, want 0", store.Puts)
	}
}

func TestTheClaimIsTheContentHash(t *testing.T) {
	claims, _ := newClaims(t)
	envelope := claims.Wrap([]byte("123456789"))
	want := fmt.Sprintf("sha256:%x", sha256.Sum256([]byte("123456789")))
	if envelope.Claim != want || envelope.Inline != nil {
		t.Errorf("Wrap = %+v, want only the claim %q", envelope, want)
	}
	wantPayload(t, claims, envelope, "123456789")
}

func TestTheSamePayloadIsStoredOnce(t *testing.T) {
	claims, store := newClaims(t)
	first, second := claims.Wrap([]byte("a large payload")), claims.Wrap([]byte("a large payload"))
	if first.Claim != second.Claim || store.Puts != 1 {
		t.Errorf("claims %q and %q, %d writes; want one claim, one write", first.Claim, second.Claim, store.Puts)
	}
	claims.Wrap([]byte("another large payload"))
	if store.Puts != 2 {
		t.Errorf("%d writes, want 2", store.Puts)
	}
}

func TestNeitherSideSharesItsSlicesWithTheCaller(t *testing.T) {
	claims, _ := newClaims(t)
	small := []byte("tiny")
	envelope := claims.Wrap(small)
	small[0] = 'X'
	wantPayload(t, claims, envelope, "tiny")[0] = 'Y'
	wantPayload(t, claims, envelope, "tiny")
}

func TestAMissingOrCorruptedBlobIsAnErrorNamingTheClaim(t *testing.T) {
	claims, store := newClaims(t)
	envelope := claims.Wrap([]byte("a large payload"))
	store.Blobs[envelope.Claim] = []byte("something else")
	for _, broken := range []valet.Envelope{envelope, {Claim: "sha256:00"}} {
		if got, err := claims.Unwrap(broken); err == nil || !strings.Contains(err.Error(), broken.Claim) {
			t.Errorf("Unwrap(%q) = %q, %v; want an error that names the claim", broken.Claim, got, err)
		}
	}
}

func TestTheLimitMustNotBeNegative(t *testing.T) {
	if _, err := valet.NewClaimCheck(valet.NewMemoryStore(), -1); err == nil {
		t.Error("a limit of -1 was accepted")
	}
}
