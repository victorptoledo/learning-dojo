package line_test

import (
	"testing"

	"dojo/line"
)

func TestFirstInFirstOut(t *testing.T) {
	var names line.Line[string]
	names.Join("Ada", "Alan")
	if got, ok := names.Next(); got != "Ada" || !ok {
		t.Errorf("Next() = %q, %v, want \"Ada\", true", got, ok)
	}
}
