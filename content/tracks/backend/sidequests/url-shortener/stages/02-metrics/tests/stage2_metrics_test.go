package shortener_test

import (
	"fmt"
	"net/http"
	"strings"
	"sync"
	"testing"

	"dojo/shortener"
)

// metrics returns GET /metrics as a map from "name{labels}" to value, checking the format.
func metrics(t *testing.T, s http.Handler) (map[string]string, string) {
	t.Helper()
	response := do(s, http.MethodGet, "/metrics", "")
	if response.Code != http.StatusOK {
		t.Fatalf("GET /metrics: status %d", response.Code)
	}
	if got := response.Header().Get("Content-Type"); !strings.HasPrefix(got, "text/plain") {
		t.Errorf("Content-Type %q, want text/plain; version=0.0.4", got)
	}
	values := map[string]string{}
	for _, line := range strings.Split(response.Body.String(), "\n") {
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		name, value, ok := strings.Cut(line, " ")
		if !ok {
			t.Fatalf("metric line %q is not `name value`", line)
		}
		values[name] = value
	}
	return values, response.Body.String()
}

func want(t *testing.T, values map[string]string, name, value string) {
	t.Helper()
	if got, ok := values[name]; !ok || got != value {
		t.Errorf("%s = %q, want %s", name, got, value)
	}
}

func TestMetricsHaveTheirTypeLines(t *testing.T) {
	s := open(t, dataFile(t))
	shorten(t, s, "https://example.com/a")
	_, body := metrics(t, s)
	for _, line := range []string{
		"# TYPE shortener_links gauge",
		"# TYPE shortener_redirects_total counter",
		"# TYPE shortener_requests_total counter",
	} {
		if !strings.Contains(body, line+"\n") {
			t.Errorf("no %q line in:\n%s", line, body)
		}
	}
}

func TestMetricsCountLinksRedirectsAndStatuses(t *testing.T) {
	s := open(t, dataFile(t))
	_, a := shorten(t, s, "https://example.com/a")
	shorten(t, s, "https://example.com/b")
	shorten(t, s, "https://example.com/a")
	for range 3 {
		do(s, http.MethodGet, "/"+a.Code, "")
	}
	do(s, http.MethodGet, "/Zz9Zz9Z", "")
	do(s, http.MethodPost, "/links", "nope")
	values, _ := metrics(t, s)
	want(t, values, "shortener_links", "2")
	want(t, values, "shortener_redirects_total", "3")
	want(t, values, `shortener_requests_total{status="200"}`, "1")
	want(t, values, `shortener_requests_total{status="201"}`, "2")
	want(t, values, `shortener_requests_total{status="301"}`, "3")
	want(t, values, `shortener_requests_total{status="400"}`, "1")
	want(t, values, `shortener_requests_total{status="404"}`, "1")
}

func TestStatusLinesAreSortedAndMetricsIsNotCounted(t *testing.T) {
	s := open(t, dataFile(t))
	do(s, http.MethodGet, "/Zz9Zz9Z", "")
	do(s, http.MethodGet, "/healthz", "")
	metrics(t, s)
	values, body := metrics(t, s)
	want(t, values, `shortener_requests_total{status="200"}`, "1")
	want(t, values, `shortener_requests_total{status="404"}`, "1")
	if len(values) != 4 {
		t.Errorf("want 4 metric lines (links, redirects, 200, 404), got:\n%s", body)
	}
	if strings.Index(body, `status="200"`) > strings.Index(body, `status="404"`) {
		t.Errorf("status lines are not sorted by code:\n%s", body)
	}
}

func TestTheGaugeCountsLinksLoadedFromTheFile(t *testing.T) {
	file := dataFile(t)
	first, err := shortener.Open(file, base)
	if err != nil {
		t.Fatal(err)
	}
	for i := range 3 {
		shorten(t, first, fmt.Sprintf("https://example.com/%d", i))
	}
	_ = first.Close()

	again := open(t, file)
	values, _ := metrics(t, again)
	want(t, values, "shortener_links", "3")
	want(t, values, "shortener_redirects_total", "0")
}

func TestConcurrentRedirectsAreAllCounted(t *testing.T) {
	s := open(t, dataFile(t))
	_, a := shorten(t, s, "https://example.com/a")
	var wg sync.WaitGroup
	for range 100 {
		wg.Go(func() { do(s, http.MethodGet, "/"+a.Code, "") })
	}
	wg.Wait()
	values, _ := metrics(t, s)
	want(t, values, "shortener_redirects_total", "100")
	want(t, values, `shortener_requests_total{status="301"}`, "100")
}
