package access_test

import (
	"testing"

	"dojo/access"
)

func TestAnEditorCanRead(t *testing.T) {
	rbac, err := access.NewRBAC(
		map[string][]string{"viewer": {"documents:read"}, "editor": {"documents:write"}},
		map[string][]string{"editor": {"viewer"}})
	if err != nil {
		t.Fatal(err)
	}
	if !rbac.Allows([]string{"editor"}, "documents:read") {
		t.Error("an editor cannot read")
	}
}

func TestAnEmailIsMaskedWithoutTheScope(t *testing.T) {
	redacted := access.Redact(map[string]any{"email": "ana@example.com"}, map[string]access.PiiKind{"email": access.Email}, nil)
	if redacted["email"] != "a***@example.com" {
		t.Errorf("the email is %v", redacted["email"])
	}
}
