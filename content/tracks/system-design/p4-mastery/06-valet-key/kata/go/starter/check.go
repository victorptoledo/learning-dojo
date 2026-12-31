package valet

// Permission is what a valet key allows.
type Permission string

const (
	Read  Permission = "read"
	Write Permission = "write"
)

// Check is the outcome of checking a signed URL.
type Check string

// The outcomes, in the order the checks are made.
const (
	OK              Check = "ok"
	Malformed       Check = "malformed"
	BadSignature    Check = "bad signature"
	Expired         Check = "expired"
	WrongPermission Check = "wrong permission"
	TooLarge        Check = "too large"
)
