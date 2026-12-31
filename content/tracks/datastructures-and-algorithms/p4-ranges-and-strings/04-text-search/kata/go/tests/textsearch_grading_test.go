package textsearch_test

import (
	"fmt"
	"math/rand"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/textsearch"
)

const limit = 6 * time.Second

func letters(random *rand.Rand, length, alphabet int) string {
	text := make([]byte, length)
	for i := range text {
		text[i] = byte('a' + random.Intn(alphabet))
	}
	return string(text)
}

// ---- slow references ----

func slowPrefixFunction(p string) []int {
	pi := make([]int, len(p))
	for i := range p {
		k := i
		for p[:k] != p[i+1-k:i+1] {
			k--
		}
		pi[i] = k
	}
	return pi
}

func slowFind(text, pattern string) []int {
	var starts []int
	for i := range text {
		if strings.HasPrefix(text[i:], pattern) {
			starts = append(starts, i)
		}
	}
	return starts
}

func slowPeriod(s string) int {
	for p := 1; p <= len(s); p++ {
		if strings.Repeat(s[:p], len(s)/p) == s {
			return p
		}
	}
	return 0
}

func slowRepeated(s string) string {
	for length := len(s) - 1; length > 0; length-- {
		for i := 0; i+length <= len(s); i++ {
			if strings.Contains(s[i+1:], s[i:i+length]) {
				return s[i : i+length]
			}
		}
	}
	return ""
}

func TestEveryFunctionMatchesASlowReference(t *testing.T) {
	random := rand.New(rand.NewSource(1))
	for range 600 {
		alphabet := 1 + random.Intn(3)
		text := letters(random, random.Intn(30), alphabet)
		pattern := letters(random, 1+random.Intn(5), alphabet)
		check(t, "PrefixFunction "+pattern, textsearch.PrefixFunction(pattern), slowPrefixFunction(pattern))
		if got, want := must(textsearch.FindAll(text, pattern)), slowFind(text, pattern); !slices.Equal(got, want) {
			t.Errorf("FindAll(%q, %q) = %v, want %v", text, pattern, got, want)
		}
		check(t, "SmallestPeriod "+text, textsearch.SmallestPeriod(text), slowPeriod(text))
		check(t, "LongestRepeated "+text, textsearch.LongestRepeated(text), slowRepeated(text))
		length := 1 + random.Intn(4)
		var patterns []string
		want := map[string]int{}
		for range 1 + random.Intn(5) {
			p := letters(random, length, alphabet)
			patterns = append(patterns, p)
			want[p] = len(slowFind(text, p))
		}
		check(t, fmt.Sprintf("CountAll %q %v", text, patterns), must(textsearch.CountAll(text, patterns)), want)
		if t.Failed() {
			return
		}
	}
}

func TestPeriodsAndEdges(t *testing.T) {
	// the border of abaab does not divide its length
	for s, want := range map[string]int{"": 0, "q": 1, "abaab": 5, "abaabaaba": 3} {
		check(t, fmt.Sprintf("SmallestPeriod %q", s), textsearch.SmallestPeriod(s), want)
	}
	// occurrences may overlap; among the longest, the one that occurs first
	for s, want := range map[string]string{"": "", "x": "", "aaaa": "aaa", "abxyab": "ab", "abcdcdab": "ab", "😀x😀": "😀"} {
		check(t, fmt.Sprintf("LongestRepeated %q", s), textsearch.LongestRepeated(s), want)
	}
	check(t, "the length of PrefixFunction of nothing", len(textsearch.PrefixFunction("")), 0)
	check(t, "the matches in nothing", len(must(textsearch.FindAll("", "a"))), 0)
	check(t, "the matches of a longer pattern", len(must(textsearch.FindAll("ab", "abc"))), 0)
	check(t, "FindAll of an emoji", must(textsearch.FindAll("é😀é😀", "😀")), []int{2, 8})
	check(t, "CountAll without patterns", len(must(textsearch.CountAll("abc", nil))), 0)
	check(t, "CountAll of a longer pattern", must(textsearch.CountAll("abc", []string{"abcd"})), map[string]int{"abcd": 0})
	check(t, "CountAll of a repeated pattern", must(textsearch.CountAll("aaaa", []string{"aa", "aa"})), map[string]int{"aa": 3})
}

func TestBadInputIsAnError(t *testing.T) {
	if _, err := textsearch.FindAll("abc", ""); err == nil {
		t.Error("FindAll accepted an empty pattern")
	}
	for _, patterns := range [][]string{{"ab", "abc"}, {""}, {"a", ""}} {
		if _, err := textsearch.CountAll("abc", patterns); err == nil {
			t.Errorf("CountAll accepted %q", patterns)
		}
	}
}

// ---- scale ----

func TestRepetitiveTextAndPattern(t *testing.T) {
	text, pattern := strings.Repeat("a", 4_000_000), strings.Repeat("a", 1_000_000)
	within(t, limit, func() {
		starts := must(textsearch.FindAll(text, pattern))
		if len(starts) != 3_000_001 || starts[2_999_999] != 2_999_999 {
			t.Errorf("FindAll found %d matches, want 3000001", len(starts))
		}
		check(t, "the matches of a…ab", len(must(textsearch.FindAll(text, pattern+"b"))), 0)
	})
	within(t, limit, func() {
		check(t, "the period of a…a", textsearch.SmallestPeriod(text), 1)
		check(t, "the period of a…ab", textsearch.SmallestPeriod(text+"b"), 4_000_001)
	})
}

func TestManyPatternsOfOneLength(t *testing.T) {
	random := rand.New(rand.NewSource(2))
	text := letters(random, 1_000_000, 2)
	var patterns []string // an even index: cut from the text; an odd one: random
	for range 20_000 {
		at := random.Intn(len(text) - 300)
		patterns = append(patterns, text[at:at+300], letters(random, 300, 2))
	}
	within(t, limit, func() {
		counts := must(textsearch.CountAll(text, patterns))
		for i, p := range patterns {
			if counts[p] != 1-i%2 {
				t.Fatalf("pattern %d occurs %d times, want %d", i, counts[p], 1-i%2)
			}
		}
	})
}

func TestVeryLongPatterns(t *testing.T) {
	random := rand.New(rand.NewSource(4))
	text := letters(random, 1_000_000, 2)
	var patterns []string
	for range 40 {
		at := random.Intn(940_000)
		patterns = append(patterns, text[at:at+60_000])
	}
	within(t, limit, func() {
		counts := must(textsearch.CountAll(text, patterns))
		for i, p := range patterns {
			if counts[p] != 1 {
				t.Fatalf("pattern %d occurs %d times, want 1", i, counts[p])
			}
		}
	})
}

func TestLongestRepeatInALongText(t *testing.T) {
	random := rand.New(rand.NewSource(3))
	planted := letters(random, 500, 13)
	text := letters(random, 100_000, 13) + "<" + planted + ">" + letters(random, 150_000, 13) + "[" + planted + "]" + letters(random, 50_000, 13)
	twice := letters(random, 150_000, 4)
	within(t, limit, func() {
		check(t, "LongestRepeated of a long text", textsearch.LongestRepeated(text), planted)
		if textsearch.LongestRepeated(twice+twice) != twice {
			t.Error("LongestRepeated missed the first half of a text written twice")
		}
	})
}
