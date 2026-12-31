package sharded

import (
	"crypto/md5"
	"encoding/binary"
)

// Hash64 is the first 8 bytes of the MD5 digest of the text.
func Hash64(text string) uint64 {
	h1, _ := Hash128(text)
	return h1
}

// Hash128 returns the first and the last 8 bytes of the MD5 digest of the text.
func Hash128(text string) (h1, h2 uint64) {
	digest := md5.Sum([]byte(text))
	return binary.BigEndian.Uint64(digest[:8]), binary.BigEndian.Uint64(digest[8:])
}
