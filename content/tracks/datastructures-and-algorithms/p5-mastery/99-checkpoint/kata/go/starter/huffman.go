package huffman

const (
	// Symbols is the number of byte values.
	Symbols = 256
	// MaxLength is the longest code that is allowed.
	MaxLength = 62
)

// Archive holds the code length of each byte value, the number of bits written and the packed bits.
type Archive struct {
	Lengths  [Symbols]int
	BitCount int
	Bits     []byte
}

// CodeLengths gives the Huffman code length of each byte value, 0 for the unused ones.
func CodeLengths(frequencies [Symbols]int) ([Symbols]int, error) {
	panic("todo code lengths")
}

// CanonicalCodes gives the canonical code of each byte value, 0 for the unused ones.
func CanonicalCodes(lengths [Symbols]int) ([Symbols]uint64, error) {
	panic("todo canonical codes")
}

// Encode compresses bytes into an archive.
func Encode(data []byte) Archive {
	panic("todo encode")
}

// Decode restores the bytes of an archive; a damaged archive is an error.
func Decode(archive Archive) ([]byte, error) {
	panic("todo decode")
}
