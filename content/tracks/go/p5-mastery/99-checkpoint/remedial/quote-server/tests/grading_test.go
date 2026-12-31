package quotes_test

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"io"
	"log/slog"
	"net"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"dojo/quotes"
)

// logged returns a logger and a function that reads its records.
func logged(t *testing.T) (*slog.Logger, func() []map[string]any) {
	t.Helper()
	var buf bytes.Buffer
	return slog.New(slog.NewJSONHandler(&buf, nil)), func() []map[string]any {
		var records []map[string]any
		decoder := json.NewDecoder(&buf)
		for {
			var record map[string]any
			if err := decoder.Decode(&record); err != nil {
				return records
			}
			records = append(records, record)
		}
	}
}

func get(h http.Handler, r *http.Request) *httptest.ResponseRecorder {
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	return w
}

func wantError(t *testing.T, w *httptest.ResponseRecorder, status int) {
	t.Helper()
	var body map[string]string
	_ = json.Unmarshal(w.Body.Bytes(), &body)
	if w.Code != status || body["error"] == "" {
		t.Errorf("got %d %q, want %d with a JSON error", w.Code, w.Body, status)
	}
}

func slow(ctx context.Context) (string, error) {
	select {
	case <-ctx.Done():
		return "", ctx.Err()
	case <-time.After(10 * time.Second):
		return "too late", nil
	}
}

func TestASlowSourceIs504(t *testing.T) {
	logger, _ := logged(t)
	h := quotes.QuoteHandler(slow, 10*time.Millisecond, logger)
	wantError(t, get(h, httptest.NewRequest("GET", "/quote", nil)), http.StatusGatewayTimeout)
}

func TestTheSourceStopsWhenTheClientLeaves(t *testing.T) {
	logger, _ := logged(t)
	ctx, cancel := context.WithCancel(t.Context())
	cancel()
	start := time.Now()
	get(quotes.QuoteHandler(slow, time.Minute, logger), httptest.NewRequestWithContext(ctx, "GET", "/quote", nil))
	if time.Since(start) > 5*time.Second {
		t.Error("the source went on after the request was cancelled: derive its context from r.Context()")
	}
}

func TestARealErrorGoesToTheLogOnly(t *testing.T) {
	logger, records := logged(t)
	source := func(context.Context) (string, error) { return "", errors.New("password hunter2 rejected") }
	w := get(quotes.QuoteHandler(source, time.Second, logger), httptest.NewRequest("GET", "/quote", nil))
	wantError(t, w, http.StatusInternalServerError)
	if strings.Contains(w.Body.String(), "hunter2") {
		t.Errorf("the client saw the real error: %s", w.Body)
	}
	got := records()
	if len(got) != 1 || got[0]["level"] != "ERROR" || got[0]["msg"] != "source failed" || got[0]["error"] != "password hunter2 rejected" {
		t.Errorf("log = %v, want one ERROR \"source failed\" with the error", got)
	}
}

func TestTheAccessLogHasTheStatus(t *testing.T) {
	logger, records := logged(t)
	h := quotes.AccessLog(logger, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/missing" {
			w.WriteHeader(http.StatusNotFound)
		}
		_, _ = io.WriteString(w, "body")
	}))
	if w := get(h, httptest.NewRequest("GET", "/missing", nil)); w.Code != 404 || w.Body.String() != "body" {
		t.Errorf("got %d %q through the log, want 404 body", w.Code, w.Body)
	}
	get(h, httptest.NewRequest("POST", "/here?token=x", nil))
	got := records()
	if len(got) != 2 {
		t.Fatalf("%d records, want 2", len(got))
	}
	for i, want := range []map[string]any{
		{"level": "INFO", "msg": "request", "method": "GET", "path": "/missing", "status": 404.0},
		{"level": "INFO", "msg": "request", "method": "POST", "path": "/here", "status": 200.0},
	} {
		for key, value := range want {
			if got[i][key] != value {
				t.Errorf("record %d: %s = %v, want %v", i, key, got[i][key], value)
			}
		}
	}
}

func TestAPanicIsA500(t *testing.T) {
	logger, records := logged(t)
	h := quotes.Recover(logger, http.HandlerFunc(func(http.ResponseWriter, *http.Request) { panic("secret plan") }))
	w := get(h, httptest.NewRequest("GET", "/", nil))
	wantError(t, w, http.StatusInternalServerError)
	if strings.Contains(w.Body.String(), "secret plan") {
		t.Errorf("the client saw the panic: %s", w.Body)
	}
	if got := records(); len(got) != 1 || got[0]["level"] != "ERROR" || got[0]["msg"] != "panic" || got[0]["value"] != "secret plan" {
		t.Errorf("log = %v, want one ERROR \"panic\" with its value", got)
	}
}

// serve starts Run with a handler that says when it has started and waits for release.
func serve(t *testing.T, grace time.Duration, release <-chan struct{}) (stop func(), answer <-chan string, result <-chan error) {
	t.Helper()
	ln, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	started := make(chan struct{})
	h := http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		close(started)
		<-release
		_, _ = io.WriteString(w, "finished")
	})
	ctx, cancel := context.WithCancel(t.Context())
	done := make(chan error, 1)
	go func() { done <- quotes.Run(ctx, ln, h, grace) }()
	body := make(chan string, 1)
	go func() {
		response, err := http.Get("http://" + ln.Addr().String())
		if err != nil {
			body <- err.Error()
			return
		}
		defer response.Body.Close()
		text, _ := io.ReadAll(response.Body)
		body <- string(text)
	}()
	select {
	case <-started:
	case <-time.After(5 * time.Second):
		t.Fatal("the server did not answer")
	}
	return cancel, body, done
}

func TestRunFinishesTheRequestsInFlight(t *testing.T) {
	release := make(chan struct{})
	stop, answer, result := serve(t, 5*time.Second, release)
	stop()
	time.Sleep(20 * time.Millisecond)
	close(release)
	if got := <-answer; got != "finished" {
		t.Errorf("the request in flight got %q, want \"finished\"", got)
	}
	if err := <-result; err != nil {
		t.Errorf("Run = %v, want nil", err)
	}
}

func TestRunGivesUpAfterTheGracePeriod(t *testing.T) {
	release := make(chan struct{})
	defer close(release)
	stop, _, result := serve(t, 20*time.Millisecond, release)
	stop()
	select {
	case err := <-result:
		if !errors.Is(err, context.DeadlineExceeded) {
			t.Errorf("Run = %v, want DeadlineExceeded", err)
		}
	case <-time.After(5 * time.Second):
		t.Error("Run did not give up")
	}
}

func TestRunReportsAServerThatCannotServe(t *testing.T) {
	ln, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	_ = ln.Close()
	result := make(chan error, 1)
	go func() { result <- quotes.Run(t.Context(), ln, http.NotFoundHandler(), time.Second) }()
	select {
	case err := <-result:
		if err == nil {
			t.Error("Run on a closed listener = nil, want an error")
		}
	case <-time.After(5 * time.Second):
		t.Error("Run did not return when serving failed")
	}
}
