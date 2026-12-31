package tally_test

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"

	"dojo/tally"
)

func call(h http.Handler, method, path, body string) *httptest.ResponseRecorder {
	w := httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest(method, path, strings.NewReader(body)))
	return w
}

func wantTally(t *testing.T, w *httptest.ResponseRecorder, want tally.Tally) {
	t.Helper()
	var got tally.Tally
	if err := json.Unmarshal(w.Body.Bytes(), &got); err != nil {
		t.Fatalf("status %d, body %q: %v", w.Code, w.Body, err)
	}
	if w.Code != http.StatusOK || got != want {
		t.Errorf("got %d %+v, want 200 %+v", w.Code, got, want)
	}
}

func wantError(t *testing.T, w *httptest.ResponseRecorder, status int) {
	t.Helper()
	var body map[string]string
	_ = json.Unmarshal(w.Body.Bytes(), &body)
	if w.Code != status || body["error"] == "" {
		t.Errorf("got %d %q, want %d with an error", w.Code, w.Body, status)
	}
	if got := w.Header().Get("Content-Type"); got != "application/json" {
		t.Errorf("Content-Type = %q, want application/json", got)
	}
}

func TestTheZeroValueWorks(t *testing.T) {
	var tallies tally.Tallies
	if _, ok := tallies.Get("tea"); ok || tallies.Delete("tea") {
		t.Error("an empty Tallies has a tea counter")
	}
	if got := tallies.Add("tea", 2); got != 2 {
		t.Errorf("Add = %d, want 2", got)
	}
}

func TestPostAddsAndGetReads(t *testing.T) {
	h := tally.NewHandler(&tally.Tallies{})
	wantTally(t, call(h, "POST", "/tallies/tea", `{"by": 5}`), tally.Tally{Name: "tea", Value: 5})
	wantTally(t, call(h, "POST", "/tallies/tea", `{"by": -2}`), tally.Tally{Name: "tea", Value: 3})
	wantTally(t, call(h, "GET", "/tallies/tea", ""), tally.Tally{Name: "tea", Value: 3})
}

func TestAMissingByIsOneAndZeroIsZero(t *testing.T) {
	h := tally.NewHandler(&tally.Tallies{})
	wantTally(t, call(h, "POST", "/tallies/tea", `{"by": 0}`), tally.Tally{Name: "tea", Value: 0})
	wantTally(t, call(h, "GET", "/tallies/tea", ""), tally.Tally{Name: "tea", Value: 0})
	wantTally(t, call(h, "POST", "/tallies/tea", ""), tally.Tally{Name: "tea", Value: 1})
	wantTally(t, call(h, "POST", "/tallies/tea", "{}"), tally.Tally{Name: "tea", Value: 2})
}

func TestABadBodyChangesNothing(t *testing.T) {
	h := tally.NewHandler(&tally.Tallies{})
	for _, body := range []string{"five", `{"by": "5"}`, `{"by": 1.5}`, `{"by":`, "[]"} {
		wantError(t, call(h, "POST", "/tallies/tea", body), http.StatusBadRequest)
	}
	wantError(t, call(h, "GET", "/tallies/tea", ""), http.StatusNotFound)
}

func TestDelete(t *testing.T) {
	h := tally.NewHandler(&tally.Tallies{})
	call(h, "POST", "/tallies/tea", "")
	if w := call(h, "DELETE", "/tallies/tea", ""); w.Code != http.StatusNoContent || w.Body.Len() != 0 {
		t.Errorf("DELETE = %d %q, want 204 without a body", w.Code, w.Body)
	}
	wantError(t, call(h, "DELETE", "/tallies/tea", ""), http.StatusNotFound)
}

func TestAWrongMethodIs405(t *testing.T) {
	w := call(tally.NewHandler(&tally.Tallies{}), "PUT", "/tallies/tea", "")
	if w.Code != http.StatusMethodNotAllowed || !strings.Contains(w.Header().Get("Allow"), "POST") {
		t.Errorf("PUT = %d, Allow %q, want 405 from the mux", w.Code, w.Header().Get("Allow"))
	}
}

func TestConcurrentRequests(t *testing.T) {
	h := tally.NewHandler(&tally.Tallies{})
	var wg sync.WaitGroup
	for range 50 {
		wg.Go(func() {
			call(h, "POST", "/tallies/tea", "")
			call(h, "GET", "/tallies/tea", "")
		})
	}
	wg.Wait()
	wantTally(t, call(h, "GET", "/tallies/tea", ""), tally.Tally{Name: "tea", Value: 50})
}
