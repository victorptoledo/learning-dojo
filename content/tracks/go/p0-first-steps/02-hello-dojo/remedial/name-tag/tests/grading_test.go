package tag_test

import (
	"testing"

	"dojo/tag"
)

func TestTagTrimsTheName(t *testing.T) {
	if got, want := tag.Tag("  Ada Lovelace\t", 12), "Ada Lovelace (table 12)"; got != want {
		t.Errorf("Tag = %q, want %q", got, want)
	}
}

func TestTagWithoutAName(t *testing.T) {
	for _, name := range []string{"", "   "} {
		if got, want := tag.Tag(name, 1), "Guest (table 1)"; got != want {
			t.Errorf("Tag(%q, 1) = %q, want %q", name, got, want)
		}
	}
}

func TestTagWithoutATable(t *testing.T) {
	for _, table := range []int{0, -1} {
		if got, want := tag.Tag("Ada", table), "Ada"; got != want {
			t.Errorf("Tag(\"Ada\", %d) = %q, want %q", table, got, want)
		}
	}
}

func TestHide(t *testing.T) {
	for secret, want := range map[string]string{
		"dojo": "d***",
		"a":    "a",
		"":     "",
		"água": "á***",
		"日本語":  "日**",
		"a b":  "a**",
	} {
		if got := tag.Hide(secret); got != want {
			t.Errorf("Hide(%q) = %q, want %q", secret, got, want)
		}
	}
}
