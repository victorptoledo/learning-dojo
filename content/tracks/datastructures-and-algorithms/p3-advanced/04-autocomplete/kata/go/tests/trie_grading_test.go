package autocomplete_test

import (
	"math/rand"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/autocomplete"
)

func randomWord(random *rand.Rand, length, alphabet int) string {
	word := make([]byte, length)
	for i := range word {
		word[i] = byte('a' + random.Intn(alphabet))
	}
	return string(word)
}

func withPrefix(words map[string]int, prefix string) []string {
	var hits []string
	for word := range words {
		if strings.HasPrefix(word, prefix) {
			hits = append(hits, word)
		}
	}
	return hits
}

func slowSuggest(words map[string]int, prefix string, k int) []string {
	hits := withPrefix(words, prefix)
	slices.Sort(hits)
	slices.SortStableFunc(hits, func(a, b string) int { return words[b] - words[a] })
	return hits[:min(k, len(hits))]
}

// slowNodeCount counts the distinct prefixes of all words: the nodes a pruned trie must have.
func slowNodeCount(words map[string]int) int {
	prefixes := map[string]bool{}
	for word := range words {
		for end := 1; end <= len(word); end++ {
			prefixes[word[:end]] = true
		}
	}
	return len(prefixes)
}

func TestRandomOperationsMatchAPlainMap(t *testing.T) {
	random := rand.New(rand.NewSource(51))
	expected := map[string]int{}
	ac := autocomplete.New()
	for step := range 4_000 {
		word := randomWord(random, 1+random.Intn(5), 3)
		if random.Intn(4) == 0 {
			_, stored := expected[word]
			delete(expected, word)
			check(t, "Remove "+word, ac.Remove(word), stored)
		} else {
			times := 1 + random.Intn(3)
			expected[word] += times
			add(t, ac, word, times)
		}
		prefix, k := randomWord(random, random.Intn(4), 3), random.Intn(5)
		check(t, "Len", ac.Len(), len(expected))
		check(t, "Frequency of "+word, ac.Frequency(word), expected[word])
		check(t, "Contains "+word, ac.Contains(word), expected[word] > 0)
		check(t, "CountWithPrefix of "+prefix, ac.CountWithPrefix(prefix), len(withPrefix(expected, prefix)))
		if got, want := ac.Suggest(prefix, k), slowSuggest(expected, prefix, k); !slices.Equal(got, want) {
			t.Errorf("Suggest(%q, %d) = %q, want %q", prefix, k, got, want)
		}
		if step%50 == 0 {
			check(t, "NodeCount after pruning", ac.NodeCount(), slowNodeCount(expected))
		}
		if t.Failed() {
			t.Fatalf("stopped after step %d", step)
		}
	}
}

func TestPrefixesThatAreWordsAndWordsThatArePrefixes(t *testing.T) {
	ac := autocomplete.New()
	add(t, ac, "car", 1)
	add(t, ac, "cart", 1)
	add(t, ac, "carton", 1)
	check(t, "NodeCount", ac.NodeCount(), 6)
	check(t, "Remove cart", ac.Remove("cart"), true)
	check(t, "NodeCount while carton still needs the t", ac.NodeCount(), 6)
	check(t, "Contains carton", ac.Contains("carton"), true)
	check(t, "Contains cart", ac.Contains("cart"), false)
	check(t, "Remove carton", ac.Remove("carton"), true)
	check(t, "NodeCount", ac.NodeCount(), 3)
	check(t, "Remove carton again", ac.Remove("carton"), false)
	check(t, "Contains ca, which is only a prefix", ac.Contains("ca"), false)
	check(t, `CountWithPrefix("")`, ac.CountWithPrefix(""), 1)
	check(t, `CountWithPrefix("x")`, ac.CountWithPrefix("x"), 0)
	check(t, "the suggestions for x", len(ac.Suggest("x", 3)), 0)
	check(t, `Suggest("", 10)`, ac.Suggest("", 10), []string{"car"})
}

func TestBadInputIsRefused(t *testing.T) {
	ac := autocomplete.New()
	if ac.Add("", 1) == nil {
		t.Error("Add accepted the empty word")
	}
	if ac.Add("a", 0) == nil {
		t.Error("Add accepted 0 searches")
	}
	check(t, `Remove("")`, ac.Remove(""), false)
	check(t, "Len", ac.Len(), 0)
	add(t, ac, "a", 1)
	check(t, "the number of suggestions with k = -1", len(ac.Suggest("a", -1)), 0)
}

func TestACharacterIsARuneNotAByte(t *testing.T) {
	ac := autocomplete.New()
	add(t, ac, "é", 1)
	add(t, ac, "éa", 1)
	add(t, ac, "è", 1)
	check(t, "NodeCount", ac.NodeCount(), 3)
	check(t, `Remove("éa")`, ac.Remove("éa"), true)
	check(t, "NodeCount", ac.NodeCount(), 2)
	check(t, `Suggest("", 5)`, ac.Suggest("", 5), []string{"è", "é"})
}

func TestManyWordsAndManyQueriesAreFast(t *testing.T) {
	random := rand.New(rand.NewSource(52))
	words, distinct := make([]string, 200_000), map[string]bool{}
	for i := range words {
		words[i] = randomWord(random, 1+random.Intn(12), 26)
		distinct[words[i]] = true
	}
	ac := autocomplete.New()
	within(t, 6*time.Second, func() {
		for _, word := range words {
			add(t, ac, word, 1+random.Intn(8))
		}
		for _, word := range words {
			if ac.CountWithPrefix(word[:min(3, len(word))]) == 0 {
				t.Fatalf("no words with the beginning of %q", word)
			}
			if len(word) >= 6 && len(ac.Suggest(word[:6], 5)) == 0 {
				t.Fatalf("no suggestions for the beginning of %q", word)
			}
		}
	})
	check(t, "Len", ac.Len(), len(distinct))
	top := ac.Suggest("", 3)
	if len(top) != 3 || ac.Frequency(top[0]) < ac.Frequency(top[1]) || ac.Frequency(top[1]) < ac.Frequency(top[2]) {
		t.Errorf("Suggest(\"\", 3) = %q, want three words, the most frequent first", top)
	}
}
