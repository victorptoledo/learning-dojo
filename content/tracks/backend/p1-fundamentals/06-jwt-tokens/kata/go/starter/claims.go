package jwt

import (
	"errors"
	"time"
)

// Claims is what a token says: who (sub), until when (exp) and with which roles.
type Claims struct {
	Subject   string
	ExpiresAt time.Time
	Roles     []string
}

// Why a token is refused.
var (
	ErrMalformed            = errors.New("malformed")
	ErrUnsupportedAlgorithm = errors.New("unsupported algorithm")
	ErrBadSignature         = errors.New("bad signature")
	ErrExpired              = errors.New("expired")
)
