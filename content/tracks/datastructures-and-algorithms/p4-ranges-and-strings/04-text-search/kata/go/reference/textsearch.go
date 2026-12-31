package textsearch

import (
	"errors"
	"iter"
	"math/bits"
	"math/rand"
)

const mod = 1<<61 - 1

// base is random, so that nobody can prepare collisions.
var base = 1<<20 + uint64(rand.Int63n(1<<60))

// PrefixFunction gives, for each prefix of p, the length of its longest proper prefix that is
// also its suffix.
func PrefixFunction(p string) []int {
	pi := make([]int, len(p))
	k := 0
	for i := 1; i < len(p); i++ {
		for k > 0 && p[i] != p[k] {
			k = pi[k-1]
		}
		if p[i] == p[k] {
			k++
		}
		pi[i] = k
	}
	return pi
}

// FindAll returns every start of the pattern in the text, overlapping matches included, in order.
func FindAll(text, pattern string) ([]int, error) {
	if pattern == "" {
		return nil, errors.New("empty pattern")
	}
	pi := PrefixFunction(pattern)
	var starts []int
	k := 0
	for i := range len(text) {
		for k > 0 && text[i] != pattern[k] {
			k = pi[k-1]
		}
		if text[i] == pattern[k] {
			k++
		}
		if k == len(pattern) {
			starts = append(starts, i-k+1)
			k = pi[k-1]
		}
	}
	return starts, nil
}

// SmallestPeriod is the smallest p such that s is its first p bytes repeated; 0 for "".
func SmallestPeriod(s string) int {
	if s == "" {
		return 0
	}
	period := len(s) - PrefixFunction(s)[len(s)-1]
	if len(s)%period != 0 {
		return len(s)
	}
	return period
}

// CountAll tells how often each pattern occurs in the text; all patterns have the same,
// positive length.
func CountAll(text string, patterns []string) (map[string]int, error) {
	counts := map[string]int{}
	byHash := map[uint64][]string{}
	for _, pattern := range patterns {
		if pattern == "" {
			return nil, errors.New("empty pattern")
		}
		if len(pattern) != len(patterns[0]) {
			return nil, errors.New("patterns of different lengths")
		}
		if _, seen := counts[pattern]; seen {
			continue
		}
		counts[pattern] = 0
		for _, hash := range windowHashes(pattern, len(pattern)) {
			byHash[hash] = append(byHash[hash], pattern)
		}
	}
	if len(patterns) == 0 {
		return counts, nil
	}
	length := len(patterns[0])
	for start, hash := range windowHashes(text, length) {
		for _, pattern := range byHash[hash] {
			if text[start:start+length] == pattern { // hashes can collide
				counts[pattern]++
			}
		}
	}
	return counts, nil
}

// LongestRepeated is the longest substring that occurs at least twice, the earliest one on ties.
func LongestRepeated(s string) string {
	best := ""
	low, high := 0, len(s)-1 // the length of the answer is in [low, high]
	for low < high {
		length := (low + high + 1) / 2
		if start := firstRepeated(s, length); start < 0 {
			high = length - 1
		} else {
			low, best = length, s[start:start+length]
		}
	}
	return best
}

// firstRepeated is the earliest start of a substring of this length that occurs again, or -1.
func firstRepeated(s string, length int) int {
	first := map[uint64]int{}
	best := -1
	for start, hash := range windowHashes(s, length) {
		earlier, seen := first[hash]
		if !seen {
			first[hash] = start
			continue
		}
		// the bytes are compared only when the repeat improves the answer
		if (best < 0 || earlier < best) && s[earlier:earlier+length] == s[start:start+length] {
			best = earlier
		}
	}
	return best
}

// windowHashes yields the start and the hash of every window of this length, each hash found
// in O(1) from the one before.
func windowHashes(s string, length int) iter.Seq2[int, uint64] {
	return func(yield func(int, uint64) bool) {
		high := uint64(1) // the weight of the byte that leaves the window
		for range length - 1 {
			high = multiply(high, base)
		}
		hash := uint64(0)
		for end := range len(s) {
			if end >= length {
				hash = (hash + mod - multiply(uint64(s[end-length]), high)) % mod
			}
			hash = (multiply(hash, base) + uint64(s[end])) % mod
			if end >= length-1 && !yield(end-length+1, hash) {
				return
			}
		}
	}
}

// multiply is a·b modulo 2^61-1: as 2^61 counts as 1, the bits above 61 are added to the ones below.
func multiply(a, b uint64) uint64 {
	high, low := bits.Mul64(a, b)
	return (low&mod + (low>>61 | high<<3)) % mod
}
