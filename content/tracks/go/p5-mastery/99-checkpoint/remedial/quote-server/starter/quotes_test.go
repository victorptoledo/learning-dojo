package quotes_test

import (
	"context"
	"log/slog"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"dojo/quotes"
)

func TestAQuote(t *testing.T) {
	source := func(context.Context) (string, error) { return "Less is more.", nil }
	w := httptest.NewRecorder()
	quotes.QuoteHandler(source, time.Second, slog.New(slog.DiscardHandler)).
		ServeHTTP(w, httptest.NewRequest("GET", "/quote", nil))
	if got, want := strings.TrimSpace(w.Body.String()), `{"quote":"Less is more."}`; w.Code != 200 || got != want {
		t.Errorf("got %d %s, want 200 %s", w.Code, got, want)
	}
}
