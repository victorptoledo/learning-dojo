package feed

import (
	"encoding/base64"
	"fmt"
	"strconv"
	"strings"
	"time"
)

const cursorVersion = "v1"

// cursor is where a page ended: the position of its last event, plus the filter it was issued for.
// Clients see it only as an opaque base64url string.
type cursor struct {
	position
	eventType string
}

func (c cursor) encode() string {
	raw := strings.Join([]string{
		cursorVersion, c.occurredAt.Format(time.RFC3339Nano), strconv.FormatInt(c.id, 10), c.eventType,
	}, "|")
	return base64.RawURLEncoding.EncodeToString([]byte(raw))
}

func decodeCursor(encoded, expectedType string) (cursor, error) {
	invalid := fmt.Errorf("%w: not one this API issued", ErrInvalidCursor)
	raw, err := base64.RawURLEncoding.DecodeString(encoded)
	if err != nil {
		return cursor{}, invalid
	}
	parts := strings.Split(string(raw), "|")
	if len(parts) != 4 || parts[0] != cursorVersion {
		return cursor{}, invalid
	}
	occurredAt, err := time.Parse(time.RFC3339Nano, parts[1])
	if err != nil {
		return cursor{}, invalid
	}
	id, err := strconv.ParseInt(parts[2], 10, 64)
	if err != nil {
		return cursor{}, invalid
	}
	if parts[3] != expectedType {
		return cursor{}, fmt.Errorf("%w: issued for a different filter", ErrInvalidCursor)
	}
	return cursor{position{occurredAt, id}, expectedType}, nil
}
