package valet_test

import (
	"bytes"
	"strings"
	"testing"
	"time"

	"dojo/valet"
)

func TestATamperedSizeLimitIsCaught(t *testing.T) {
	keys, err := valet.NewKeys([]byte("0123456789abcdef0123456789abcdef"), newFakeClock().now)
	if err != nil {
		t.Fatal(err)
	}
	url, err := keys.Issue("uploads/cat.jpg", valet.Write, 10*time.Minute, 1_000_000)
	if err != nil {
		t.Fatal(err)
	}
	if got := keys.Verify(url, valet.Write, 500_000); got != valet.OK {
		t.Errorf("Verify = %q, want OK", got)
	}
	tampered := strings.Replace(url, "max=1000000", "max=9000000000", 1)
	if got := keys.Verify(tampered, valet.Write, 5_000_000); got != valet.BadSignature {
		t.Errorf("Verify = %q, want BadSignature", got)
	}
}

func TestALargePayloadTravelsAsAClaim(t *testing.T) {
	claims, err := valet.NewClaimCheck(valet.NewMemoryStore(), 16)
	if err != nil {
		t.Fatal(err)
	}
	big := []byte("a payload that is longer than sixteen bytes")
	envelope := claims.Wrap(big)
	if envelope.Claim == "" {
		t.Error("the envelope should carry a claim")
	}
	if got, err := claims.Unwrap(envelope); err != nil || !bytes.Equal(got, big) {
		t.Errorf("Unwrap = %q, %v; want %q", got, err, big)
	}
}
