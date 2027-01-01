package jwt

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"strings"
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
	expires := s.now().Add(lifetime).Unix()
	head, err := json.Marshal(header{Algorithm: "HS256", Type: "JWT"})
	if err != nil {
		return "", err
	}
	body, err := json.Marshal(payload{Subject: &subject, Expires: &expires, Roles: append([]string{}, roles...)})
	if err != nil {
		return "", err
	}
	signed := encoding.EncodeToString(head) + "." + encoding.EncodeToString(body)
	return signed + "." + encoding.EncodeToString(s.sign(signed)), nil
}

// Verify returns the claims of a token, or the reason to refuse it.
func (s *Service) Verify(token string) (Claims, error) {
	parts := strings.Split(token, ".")
	if len(parts) != 3 {
		return Claims{}, ErrMalformed
	}
	var head header
	if err := decode(parts[0], &head); err != nil {
		return Claims{}, err
	}
	if head.Algorithm != "HS256" {
		return Claims{}, ErrUnsupportedAlgorithm
	}
	signature, err := encoding.DecodeString(parts[2])
	if err != nil {
		return Claims{}, ErrMalformed
	}
	if !hmac.Equal(s.sign(parts[0]+"."+parts[1]), signature) {
		return Claims{}, ErrBadSignature
	}
	var body payload
	if err := decode(parts[1], &body); err != nil {
		return Claims{}, err
	}
	if body.Subject == nil || body.Expires == nil {
		return Claims{}, ErrMalformed
	}
	expiresAt := time.Unix(*body.Expires, 0)
	if !s.now().Before(expiresAt) {
		return Claims{}, ErrExpired
	}
	return Claims{*body.Subject, expiresAt, body.Roles}, nil
}

var encoding = base64.RawURLEncoding

type header struct {
	Algorithm string `json:"alg"`
	Type      string `json:"typ"`
}

type payload struct {
	Subject *string  `json:"sub"`
	Expires *int64   `json:"exp"`
	Roles   []string `json:"roles"`
}

func (s *Service) sign(text string) []byte {
	mac := hmac.New(sha256.New, s.secret)
	mac.Write([]byte(text))
	return mac.Sum(nil)
}

// decode reads the JSON object of a part into value.
func decode(part string, value any) error {
	data, err := encoding.DecodeString(part)
	if err != nil || json.Unmarshal(data, value) != nil {
		return ErrMalformed
	}
	return nil
}
