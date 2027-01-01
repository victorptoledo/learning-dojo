package dojo_test

import (
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
)

func TestTheMigrationIsRecordedAsADecision(t *testing.T) {
	records, err := filepath.Glob("docs/adr/[0-9][0-9][0-9][0-9]-*.md")
	if err != nil || len(records) == 0 {
		t.Fatal("add a record such as docs/adr/0001-strangle-the-pricing-engine.md")
	}
	content, err := os.ReadFile(records[0])
	if err != nil {
		t.Fatal(err)
	}
	text := "\n" + strings.ReplaceAll(string(content), "\r\n", "\n")
	if !strings.Contains(text, "\n# ") {
		t.Errorf("%s needs a title line that starts with \"# \"", records[0])
	}
	sections := []string{"Status", "Context", "Decision", "Consequences"}
	var found []string
	for i, part := range strings.Split(text, "\n## ") {
		title, body, _ := strings.Cut(part, "\n")
		title, body = strings.TrimSpace(title), strings.TrimSpace(body)
		if i == 0 || !slices.Contains(sections, title) {
			continue
		}
		found = append(found, title)
		if title == "Status" {
			if !strings.HasPrefix(body, "Accepted") && !strings.HasPrefix(body, "Proposed") {
				t.Errorf("the status should start with Accepted or Proposed, not %q", body)
			}
		} else if words := len(strings.Fields(body)); words < 15 {
			t.Errorf("the section %s says too little (%d words)", title, words)
		}
	}
	if !slices.Equal(found, sections) {
		t.Errorf("the sections are %q, want %q in this order", found, sections)
	}
	if lower := strings.ToLower(text); !strings.Contains(lower, "shadow") && !strings.Contains(lower, "parallel run") {
		t.Error("the decision should say how the new pricing is checked against the old one")
	}
}
