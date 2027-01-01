package jwt_test

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"reflect"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/jwt"
)

const quarter = 15 * time.Minute

var (
	encoding = base64.RawURLEncoding
	secret   = []byte("dojo-test-secret-with-at-least-32-bytes!")
	start    = time.Date(2026, time.November, 14, 10, 0, 0, 0, time.UTC)
)

// after is the service some time after the start.
func after(elapsed time.Duration) *jwt.Service {
	return jwt.NewService(secret, func() time.Time { return start.Add(elapsed) })
}

func issue(t *testing.T, service *jwt.Service, subject string, roles ...string) string {
	t.Helper()
	token, err := service.Issue(subject, roles, quarter)
	if err != nil {
		t.Fatal(err)
	}
	return token
}

func sign(text string) []byte {
	mac := hmac.New(sha256.New, secret)
	mac.Write([]byte(text))
	return mac.Sum(nil)
}

func encode(text string) string { return encoding.EncodeToString([]byte(text)) }

// signed is a token with a correct signature, whatever it says.
func signed(header, payload string) string {
	text := encode(header) + "." + encode(payload)
	return text + "." + encoding.EncodeToString(sign(text))
}

// object decodes a part of a token.
func object(t *testing.T, part string) map[string]any {
	t.Helper()
	data, err := encoding.DecodeString(part)
	if err != nil {
		t.Fatalf("%q is not base64url without padding: %v", part, err)
	}
	var value map[string]any
	if err := json.Unmarshal(data, &value); err != nil {
		t.Fatalf("%s is not a JSON object: %v", data, err)
	}
	return value
}

func wantError(t *testing.T, service *jwt.Service, token string, want error) {
	t.Helper()
	if claims, err := service.Verify(token); !errors.Is(err, want) {
		t.Errorf("Verify(%q) = %v, %v, want the error %q", token, claims, err, want)
	}
}

func TestATokenHasThreeBase64URLPartsWithTheStandardHeader(t *testing.T) {
	parts := strings.Split(issue(t, after(0), "ada", "USER"), ".")
	if len(parts) != 3 {
		t.Fatalf("%d parts, want 3", len(parts))
	}
	if got, want := object(t, parts[0]), (map[string]any{"alg": "HS256", "typ": "JWT"}); !reflect.DeepEqual(got, want) {
		t.Errorf("header %v, want %v", got, want)
	}
}

func TestThePayloadIsReadableByAnyone(t *testing.T) {
	parts := strings.Split(issue(t, after(0), "ada", "USER", "ADMIN"), ".")
	want := map[string]any{
		"sub": "ada", "exp": float64(start.Add(quarter).Unix()), "roles": []any{"USER", "ADMIN"},
	}
	if got := object(t, parts[1]); !reflect.DeepEqual(got, want) {
		t.Errorf("payload %v, want %v", got, want)
	}
}

func TestTheSignatureIsHMACSHA256OfHeaderDotPayload(t *testing.T) {
	token := issue(t, after(0), "ada")
	dot := strings.LastIndex(token, ".")
	if got, want := token[dot+1:], encoding.EncodeToString(sign(token[:dot])); got != want {
		t.Errorf("signature %s, want %s", got, want)
	}
}

func TestAValidTokenGivesBackItsClaims(t *testing.T) {
	claims, err := after(time.Minute).Verify(issue(t, after(0), "linus", "USER"))
	if err != nil {
		t.Fatal(err)
	}
	if claims.Subject != "linus" || !claims.ExpiresAt.Equal(start.Add(quarter)) || !slices.Equal(claims.Roles, []string{"USER"}) {
		t.Errorf("claims %v", claims)
	}
}

func TestATokenWithoutRolesHasNone(t *testing.T) {
	token := signed(`{"alg": "HS256"}`, fmt.Sprintf(`{"sub": "ada", "exp": %d}`, start.Unix()+60))
	if claims, err := after(0).Verify(token); err != nil || len(claims.Roles) != 0 {
		t.Errorf("Verify() = %v, %v, want claims without roles", claims, err)
	}
}

func TestAnExpiredTokenIsRefused(t *testing.T) {
	token := issue(t, after(0), "ada")
	wantError(t, after(quarter), token, jwt.ErrExpired)
	wantError(t, after(time.Hour), token, jwt.ErrExpired)
	if _, err := after(quarter - time.Second).Verify(token); err != nil {
		t.Errorf("a second before the end: %v", err)
	}
}

func TestATamperedPayloadIsRefused(t *testing.T) {
	parts := strings.Split(issue(t, after(0), "ada", "USER"), ".")
	if len(parts) != 3 {
		t.Fatalf("%d parts, want 3", len(parts))
	}
	forged := encode(fmt.Sprintf(`{"sub": "ada", "exp": %d, "roles": ["ADMIN"]}`, start.Unix()+900))
	wantError(t, after(0), parts[0]+"."+forged+"."+parts[2], jwt.ErrBadSignature)
}

func TestAMissingOrShortSignatureIsRefused(t *testing.T) {
	token := issue(t, after(0), "ada", "USER")
	dot := strings.LastIndex(token, ".")
	wantError(t, after(0), token[:dot+1], jwt.ErrBadSignature)
	wantError(t, after(0), token[:dot+21], jwt.ErrBadSignature)
}

func TestATokenSignedWithAnotherKeyIsRefused(t *testing.T) {
	other := jwt.NewService([]byte("another-secret-that-is-also-long-enough"), func() time.Time { return start })
	wantError(t, after(0), issue(t, other, "ada"), jwt.ErrBadSignature)
}

func TestTheNoneAlgorithmIsRefused(t *testing.T) {
	payload := fmt.Sprintf(`{"sub": "root", "exp": %d}`, start.Unix()+600)
	wantError(t, after(0), encode(`{"alg": "none", "typ": "JWT"}`)+"."+encode(payload)+".", jwt.ErrUnsupportedAlgorithm)
	wantError(t, after(0), signed(`{"alg": "HS512"}`, payload), jwt.ErrUnsupportedAlgorithm)
}

func TestMalformedTokensAreRefused(t *testing.T) {
	for _, token := range []string{"not-a-token", "a.b", "a.b.c.d", "!!!.???.***", "", "W10.e30.x"} {
		wantError(t, after(0), token, jwt.ErrMalformed)
	}
}

func TestSignedTokensWithoutSubOrExpAreMalformed(t *testing.T) {
	for _, payload := range []string{`{"sub": "ada"}`, `{"exp": 1999999999}`, `[]`, `not json`} {
		wantError(t, after(0), signed(`{"alg": "HS256"}`, payload), jwt.ErrMalformed)
	}
}
