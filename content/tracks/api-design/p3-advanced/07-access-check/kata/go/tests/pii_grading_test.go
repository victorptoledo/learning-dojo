package access_test

import (
	"maps"
	"testing"

	"dojo/access"
)

var classes = map[string]access.PiiKind{
	"email": access.Email, "phone": access.Phone, "name": access.Name, "taxId": access.Secret,
}

func record() map[string]any {
	return map[string]any{
		"id": 42, "name": "Ana Souza", "email": "ana.souza@example.com", "phone": "+55 (11) 98765-4321",
		"taxId": "123.456.789-09", "plan": "pro",
	}
}

func wantRecord(t *testing.T, got, want map[string]any) {
	t.Helper()
	if !maps.Equal(got, want) {
		t.Errorf("the record is %v, want %v", got, want)
	}
}

func TestWithoutTheScopeFieldsAreMaskedAndSecretsRemoved(t *testing.T) {
	wantRecord(t, access.Redact(record(), classes, []string{"orders:read"}), map[string]any{
		"id": 42, "name": "A.", "email": "a***@example.com", "phone": "***4321", "plan": "pro",
	})
}

func TestWithPiiReadEverythingIsReturnedInANewMap(t *testing.T) {
	input := record()
	redacted := access.Redact(input, classes, []string{"pii:read"})
	wantRecord(t, redacted, record())
	redacted["id"] = 0
	wantRecord(t, input, record())
}

func TestTheInputIsNeverChangedAndNilStaysNil(t *testing.T) {
	input, want := record(), record()
	input["email"], want["email"] = nil, nil
	redacted := access.Redact(input, classes, nil)
	wantRecord(t, input, want)
	if email, ok := redacted["email"]; !ok || email != nil {
		t.Errorf("the email is %v (present: %v), want nil", email, ok)
	}
}

func TestOddValuesAreFullyMasked(t *testing.T) {
	odd := map[string]any{"email": "not-an-email", "phone": "12"}
	wantRecord(t, access.Redact(odd, classes, nil), map[string]any{"email": "***", "phone": "***"})
}
