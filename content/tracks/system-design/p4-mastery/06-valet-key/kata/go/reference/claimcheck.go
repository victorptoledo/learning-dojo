package valet

import (
	"bytes"
	"crypto/sha256"
	"errors"
	"fmt"
)

// ClaimCheck sends small payloads inline; large ones go to the blob store under their content
// hash.
type ClaimCheck struct {
	store       BlobStore
	inlineLimit int
}

// NewClaimCheck returns a claim check for payloads above inlineLimit bytes.
func NewClaimCheck(store BlobStore, inlineLimit int) (*ClaimCheck, error) {
	if inlineLimit < 0 {
		return nil, errors.New("inlineLimit must not be negative")
	}
	return &ClaimCheck{store: store, inlineLimit: inlineLimit}, nil
}

// Wrap returns the payload itself, or a claim on the blob store.
func (c *ClaimCheck) Wrap(payload []byte) Envelope {
	if len(payload) <= c.inlineLimit {
		return Envelope{Inline: bytes.Clone(payload)}
	}
	claim := contentID(payload)
	if _, found := c.store.Get(claim); !found {
		c.store.Put(claim, payload)
	}
	return Envelope{Claim: claim}
}

// Unwrap returns the payload, checked against its claim.
func (c *ClaimCheck) Unwrap(envelope Envelope) ([]byte, error) {
	if envelope.Claim == "" {
		return bytes.Clone(envelope.Inline), nil
	}
	payload, found := c.store.Get(envelope.Claim)
	if !found {
		return nil, fmt.Errorf("claim not found: %s", envelope.Claim)
	}
	if contentID(payload) != envelope.Claim {
		return nil, fmt.Errorf("claim corrupted: %s", envelope.Claim)
	}
	return payload, nil
}

func contentID(payload []byte) string {
	return fmt.Sprintf("sha256:%x", sha256.Sum256(payload))
}
