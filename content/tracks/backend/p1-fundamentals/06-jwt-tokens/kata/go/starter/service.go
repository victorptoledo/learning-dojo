package jwt

import (
	"time"
)

// Service issues and verifies HS256 JSON Web Tokens.
type Service struct {
	secret []byte
	now    func() time.Time
}

func NewService(secret []byte, now func() time.Time) *Service {
	return &Service{secret, now}
}

// Issue returns a token for the subject that expires after the lifetime.
func (s *Service) Issue(subject string, roles []string, lifetime time.Duration) (string, error) {
	panic("todo base64url(header).base64url(payload).base64url(signature)")
}

// Verify returns the claims of a token, or the reason to refuse it.
func (s *Service) Verify(token string) (Claims, error) {
	panic("todo check the token in the order of the README")
}
