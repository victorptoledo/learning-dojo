package bloom

import (
	"crypto/md5"
	"encoding/binary"
)

// Hash128 returns the first and the last 8 bytes of the MD5 digest of the text.
func Hash128(text string) (h1, h2 uint64) {
	digest := md5.Sum([]byte(text))
	return binary.BigEndian.Uint64(digest[:8]), binary.BigEndian.Uint64(digest[8:])
}
