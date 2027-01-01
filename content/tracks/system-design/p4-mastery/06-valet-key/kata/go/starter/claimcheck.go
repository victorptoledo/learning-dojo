package valet

// ClaimCheck sends small payloads inline; large ones go to the blob store under their content
// hash.
type ClaimCheck struct{}

// NewClaimCheck returns a claim check for payloads above inlineLimit bytes.
func NewClaimCheck(store BlobStore, inlineLimit int) (*ClaimCheck, error) {
	panic("todo claim check")
}

// Wrap returns the payload itself, or a claim on the blob store.
func (c *ClaimCheck) Wrap(payload []byte) Envelope {
	panic("todo wrap")
}

// Unwrap returns the payload, checked against its claim.
func (c *ClaimCheck) Unwrap(envelope Envelope) ([]byte, error) {
	panic("todo unwrap")
}
