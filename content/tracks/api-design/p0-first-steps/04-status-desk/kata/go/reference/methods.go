package desk

import (
	"net/http"
)

// IsSafe tells whether the method asks for no change of state.
func IsSafe(method string) bool {
	switch method {
	case http.MethodGet, http.MethodHead, http.MethodOptions:
		return true
	}
	return false
}

// IsIdempotent tells whether sending the request twice has the same intended effect as sending it once.
func IsIdempotent(method string) bool {
	switch method {
	case http.MethodPost, http.MethodPatch:
		return false
	}
	return true
}

// MayRetry tells whether a client may resend the request after a timeout without asking anyone.
func MayRetry(method string, hasIdempotencyKey bool) bool {
	return IsIdempotent(method) || hasIdempotencyKey
}
