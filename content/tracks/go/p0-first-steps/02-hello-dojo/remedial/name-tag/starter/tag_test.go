package tag_test

import (
	"testing"

	"dojo/tag"
)

func TestTagWithATable(t *testing.T) {
	if got, want := tag.Tag("Ada", 3), "Ada (table 3)"; got != want {
		t.Errorf("Tag(\"Ada\", 3) = %q, want %q", got, want)
	}
}
