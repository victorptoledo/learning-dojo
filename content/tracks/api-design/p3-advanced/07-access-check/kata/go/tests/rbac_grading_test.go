package access_test

import (
	"testing"

	"dojo/access"
)

func newRBAC(t *testing.T) *access.RBAC {
	t.Helper()
	rbac, err := access.NewRBAC(
		map[string][]string{
			"viewer":  {"documents:read"},
			"editor":  {"documents:write"},
			"admin":   {"users:manage", "documents:*"},
			"auditor": {"audit:read"},
		},
		map[string][]string{"editor": {"viewer"}, "admin": {"editor"}})
	if err != nil {
		t.Fatal(err)
	}
	return rbac
}

func wantAllows(t *testing.T, want bool, permission string, roles ...string) {
	t.Helper()
	if got := newRBAC(t).Allows(roles, permission); got != want {
		t.Errorf("%v on %s: %v, want %v", roles, permission, got, want)
	}
}

func TestRolesInheritTransitively(t *testing.T) {
	wantAllows(t, true, "documents:read", "editor")
	wantAllows(t, true, "documents:read", "admin")
	wantAllows(t, false, "documents:write", "viewer")
}

func TestAWildcardGrantsEveryActionOnItsTypeOnly(t *testing.T) {
	wantAllows(t, true, "documents:delete", "admin")
	wantAllows(t, false, "audit:read", "admin")
	wantAllows(t, false, "documentsx:read", "admin")
}

func TestAnyOfSeveralRolesIsEnoughAndUnknownRolesGrantNothing(t *testing.T) {
	wantAllows(t, true, "audit:read", "viewer", "auditor")
	wantAllows(t, false, "documents:read", "intern")
	wantAllows(t, false, "documents:read")
}

func TestAnInheritanceCycleIsRefused(t *testing.T) {
	_, err := access.NewRBAC(
		map[string][]string{"a": {"x:read"}},
		map[string][]string{"a": {"b"}, "b": {"c"}, "c": {"a"}})
	if err == nil {
		t.Error("a cycle gives no error")
	}
}

func TestARoleReachedByTwoPathsIsNotACycle(t *testing.T) {
	rbac, err := access.NewRBAC(
		map[string][]string{"base": {"x:read"}},
		map[string][]string{"top": {"left", "right"}, "left": {"base"}, "right": {"base"}})
	if err != nil {
		t.Fatal(err)
	}
	if !rbac.Allows([]string{"top"}, "x:read") {
		t.Error("top does not inherit from base")
	}
}
