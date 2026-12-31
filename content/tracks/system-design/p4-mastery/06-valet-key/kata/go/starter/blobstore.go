package valet

import (
	"bytes"
)

// BlobStore is object storage, as the claim check sees it.
type BlobStore interface {
	Put(id string, data []byte)
	Get(id string) (data []byte, found bool)
}

// Envelope is a message on the bus: either the payload itself (Inline) or, when Claim is not
// empty, a claim on the blob store.
type Envelope struct {
	Inline []byte
	Claim  string
}

// MemoryStore is a blob store in memory that counts its writes.
type MemoryStore struct {
	Puts  int
	Blobs map[string][]byte
}

// NewMemoryStore returns an empty store.
func NewMemoryStore() *MemoryStore { return &MemoryStore{Blobs: map[string][]byte{}} }

func (s *MemoryStore) Put(id string, data []byte) {
	s.Puts++
	s.Blobs[id] = bytes.Clone(data)
}

func (s *MemoryStore) Get(id string) ([]byte, bool) {
	data, found := s.Blobs[id]
	return bytes.Clone(data), found
}
