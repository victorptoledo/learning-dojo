package valet

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"regexp"
	"strconv"
	"strings"
	"time"
)

// MaxTTL is the longest life of a key.
const MaxTTL = time.Hour

const prefix = "/objects/"

var keyPattern = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9._/-]{0,255}$`)

// Keys issues and checks signed URLs that open one object, for a short time and up to a size.
type Keys struct {
	secret []byte
	now    func() time.Time
}

// NewKeys copies the secret, which needs at least 32 bytes.
func NewKeys(secret []byte, now func() time.Time) (*Keys, error) {
	if len(secret) < 32 {
		return nil, errors.New("the secret needs at least 32 bytes")
	}
	return &Keys{secret: bytes.Clone(secret), now: now}, nil
}

// Issue returns a signed URL for one object.
func (k *Keys) Issue(objectKey string, permission Permission, ttl time.Duration, maxBytes int64) (string, error) {
	if !validKey(objectKey) {
		return "", fmt.Errorf("invalid object key %q", objectKey)
	}
	if ttl <= 0 || ttl > MaxTTL {
		return "", fmt.Errorf("ttl must be positive and at most %v", MaxTTL)
	}
	if maxBytes <= 0 {
		return "", errors.New("maxBytes must be positive")
	}
	perm := string(permission)
	exp := strconv.FormatInt(k.now().Add(ttl).Unix(), 10)
	limit := strconv.FormatInt(maxBytes, 10)
	sig := k.sign(objectKey, perm, exp, limit)
	return fmt.Sprintf("%s%s?perm=%s&exp=%s&max=%s&sig=%s", prefix, objectKey, perm, exp, limit, sig), nil
}

// Verify returns the first check that fails, or OK.
func (k *Keys) Verify(url string, needed Permission, contentLength int64) Check {
	path, query, hasQuery := strings.Cut(url, "?")
	objectKey, hasPrefix := strings.CutPrefix(path, prefix)
	if !hasQuery || !hasPrefix || !validKey(objectKey) {
		return Malformed
	}
	fields := map[string]string{}
	for pair := range strings.SplitSeq(query, "&") {
		name, value, _ := strings.Cut(pair, "=")
		if _, repeated := fields[name]; repeated {
			return Malformed
		}
		fields[name] = value
	}
	perm, sig := fields["perm"], fields["sig"]
	exp, expErr := strconv.ParseInt(fields["exp"], 10, 64)
	limit, maxErr := strconv.ParseInt(fields["max"], 10, 64)
	_, signed := fields["sig"]
	if len(fields) != 4 || !signed || expErr != nil || maxErr != nil || (perm != "read" && perm != "write") {
		return Malformed
	}
	switch {
	case !hmac.Equal([]byte(k.sign(objectKey, perm, fields["exp"], fields["max"])), []byte(sig)):
		return BadSignature
	case k.now().Unix() >= exp:
		return Expired
	case Permission(perm) != needed:
		return WrongPermission
	case contentLength > limit:
		return TooLarge
	}
	return OK
}

func (k *Keys) sign(fields ...string) string {
	mac := hmac.New(sha256.New, k.secret)
	mac.Write([]byte(strings.Join(fields, "\n")))
	return hex.EncodeToString(mac.Sum(nil))
}

func validKey(objectKey string) bool {
	return keyPattern.MatchString(objectKey) && !strings.Contains(objectKey, "..") && !strings.Contains(objectKey, "//")
}
