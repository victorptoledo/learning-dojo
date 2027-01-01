package payments

import (
	"errors"
	"log"
	"net/http"
)

const problemTypes = "https://api.dojo.example/problems/"

func problem(status int, kind, title, detail string) Reply {
	return Reply{
		Status:  status,
		Headers: map[string]string{"Content-Type": "application/problem+json"},
		Body:    map[string]any{"type": problemTypes + kind, "title": title, "status": status, "detail": detail},
	}
}

// problemFor turns an error into a problem detail. Written for you.
func problemFor(err error) Reply {
	if errors.Is(err, ErrKeyMissing) {
		return problem(http.StatusBadRequest, "idempotency-key-missing", "Idempotency key missing", err.Error())
	}
	if _, ok := errors.AsType[KeyReusedError](err); ok {
		return problem(http.StatusUnprocessableEntity, "idempotency-key-reused", "Idempotency key reused", err.Error())
	}
	if _, ok := errors.AsType[InProgressError](err); ok {
		// The client should send the same request again a moment later.
		reply := problem(http.StatusConflict, "request-in-progress", "Request in progress", err.Error())
		reply.Headers["Retry-After"] = "1"
		return reply
	}
	if errors.Is(err, ErrGatewayUnavailable) {
		// Safe to retry with the same key.
		reply := problem(http.StatusServiceUnavailable, "gateway-unavailable", "Payment gateway unavailable", err.Error())
		reply.Headers["Retry-After"] = "2"
		return reply
	}
	log.Printf("unexpected error: %v", err)
	return problem(http.StatusInternalServerError, "internal-error", "Internal Server Error", "an unexpected error occurred")
}
