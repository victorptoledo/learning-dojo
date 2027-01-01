package access

import (
	"fmt"
	"maps"
	"slices"
	"strings"
	"unicode/utf8"
)

// PiiKind is a kind of personal data.
type PiiKind int

const (
	Email PiiKind = iota + 1
	Phone
	Name
	Secret
)

// Redact returns a new record with personal data masked, unless the scopes have pii:read.
func Redact(record map[string]any, classification map[string]PiiKind, scopes []string) map[string]any {
	redacted := maps.Clone(record)
	if slices.Contains(scopes, "pii:read") {
		return redacted
	}
	for field, value := range record {
		kind, classified := classification[field]
		switch {
		case !classified || value == nil:
		case kind == Secret:
			delete(redacted, field)
		default:
			redacted[field] = mask(kind, fmt.Sprint(value))
		}
	}
	return redacted
}

func mask(kind PiiKind, value string) string {
	const hidden = "***"
	switch kind {
	case Email:
		if at := strings.Index(value, "@"); at > 0 {
			return firstLetter(value) + hidden + value[at:]
		}
	case Phone:
		digits := strings.Map(func(r rune) rune {
			if r < '0' || r > '9' {
				return -1
			}
			return r
		}, value)
		if len(digits) >= 4 {
			return hidden + digits[len(digits)-4:]
		}
	case Name:
		if name := strings.TrimSpace(value); name != "" {
			return firstLetter(name) + "."
		}
	}
	return hidden
}

func firstLetter(text string) string {
	_, size := utf8.DecodeRuneInString(text)
	return text[:size]
}
