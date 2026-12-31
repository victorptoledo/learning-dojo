package tally_test

import (
	"net/http"
	"net/http/httptest"
	"testing"

	"dojo/tally"
)

func TestAnUnknownTallyIs404(t *testing.T) {
	w := httptest.NewRecorder()
	r := httptest.NewRequest("GET", "/tallies/tea", nil)
	tally.NewHandler(&tally.Tallies{}).ServeHTTP(w, r)
	if w.Code != http.StatusNotFound {
		t.Errorf("status = %d, want 404", w.Code)
	}
}
