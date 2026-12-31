// Package quotes serves quotes the way a production service should.
package quotes

import (
	"context"
	"encoding/json"
	"log/slog"
	"net"
	"net/http"
	"time"
)

// Source returns a quote. It stops when ctx is done.
type Source func(ctx context.Context) (string, error)

// QuoteHandler answers with a quote, or with 504 when the source takes longer than limit.
func QuoteHandler(source Source, limit time.Duration, logger *slog.Logger) http.Handler {
	panic("todo: write QuoteHandler")
}

// AccessLog logs one record per request.
func AccessLog(logger *slog.Logger, next http.Handler) http.Handler {
	panic("todo: write AccessLog")
}

// Recover turns a panic into a 500.
func Recover(logger *slog.Logger, next http.Handler) http.Handler {
	panic("todo: write Recover")
}

// Run serves until ctx ends, then lets the requests in flight finish.
func Run(ctx context.Context, ln net.Listener, handler http.Handler, grace time.Duration) error {
	panic("todo: write Run")
}

// writeError answers with status and {"error": message}.
func writeError(w http.ResponseWriter, status int, message string) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(map[string]string{"error": message})
}
