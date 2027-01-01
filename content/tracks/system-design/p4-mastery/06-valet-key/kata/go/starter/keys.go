package valet

import (
	"time"
)

// MaxTTL is the longest life of a key.
const MaxTTL = time.Hour

// Keys issues and checks signed URLs that open one object, for a short time and up to a size.
type Keys struct{}

// NewKeys copies the secret, which needs at least 32 bytes.
func NewKeys(secret []byte, now func() time.Time) (*Keys, error) {
	panic("todo keys")
}

// Issue returns a signed URL for one object.
func (k *Keys) Issue(objectKey string, permission Permission, ttl time.Duration, maxBytes int64) (string, error) {
	panic("todo issue")
}

// Verify returns the first check that fails, or OK.
func (k *Keys) Verify(url string, needed Permission, contentLength int64) Check {
	panic("todo verify")
}
