package replicated

import (
	"crypto/md5"
	"encoding/binary"
)

// Hash64 is the first 8 bytes of the MD5 digest of the text: the same value on every machine.
func Hash64(text string) uint64 {
	digest := md5.Sum([]byte(text))
	return binary.BigEndian.Uint64(digest[:8])
}
