package desk

// IsSafe tells whether the method asks for no change of state.
func IsSafe(method string) bool {
	panic("todo ")
}

// IsIdempotent tells whether sending the request twice has the same intended effect as sending it once.
func IsIdempotent(method string) bool {
	panic("todo ")
}

// MayRetry tells whether a client may resend the request after a timeout without asking anyone.
func MayRetry(method string, hasIdempotencyKey bool) bool {
	panic("todo ")
}
