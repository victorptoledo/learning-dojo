package autocomplete

import (
	"cmp"
	"errors"
	"slices"
	"unicode/utf8"
)

// Trie holds searched words with their frequencies, and answers questions about prefixes.
type Trie struct {
	root  node
	nodes int
}

type node struct {
	children  map[rune]*node
	frequency int // 0 when no word ends here
	words     int // the distinct words in this subtree
}

// New returns an empty trie.
func New() *Trie {
	return &Trie{}
}

// Add adds searches of the word.
func (t *Trie) Add(word string, times int) error {
	if word == "" {
		return errors.New("a word is required")
	}
	if times < 1 {
		return errors.New("a word is searched at least once")
	}
	added := 1
	if t.Contains(word) {
		added = 0
	}
	n := &t.root
	n.words += added
	for _, r := range word {
		child, ok := n.children[r]
		if !ok {
			if n.children == nil {
				n.children = map[rune]*node{}
			}
			child = &node{}
			n.children[r] = child
			t.nodes++
		}
		n = child
		n.words += added
	}
	n.frequency += times
	return nil
}

// Frequency is how often the word was added, 0 if it is absent.
func (t *Trie) Frequency(word string) int {
	if n := t.walk(word); n != nil {
		return n.frequency
	}
	return 0
}

// Contains tells whether the word is stored.
func (t *Trie) Contains(word string) bool {
	return t.Frequency(word) > 0
}

// Len is the number of distinct words.
func (t *Trie) Len() int {
	return t.root.words
}

// NodeCount is the number of nodes, not counting the root.
func (t *Trie) NodeCount() int {
	return t.nodes
}

// CountWithPrefix is the number of distinct words that start with the prefix.
func (t *Trie) CountWithPrefix(prefix string) int {
	if n := t.walk(prefix); n != nil {
		return n.words
	}
	return 0
}

// Suggest returns at most k words with the prefix, the most frequent first, then alphabetical.
func (t *Trie) Suggest(prefix string, k int) []string {
	type entry struct {
		word string
		node *node
	}
	var stack, hits []entry
	if start := t.walk(prefix); start != nil {
		stack = append(stack, entry{prefix, start})
	}
	for len(stack) > 0 {
		top := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		if top.node.frequency > 0 {
			hits = append(hits, top)
		}
		for r, child := range top.node.children {
			stack = append(stack, entry{top.word + string(r), child})
		}
	}
	slices.SortFunc(hits, func(a, b entry) int {
		return cmp.Or(cmp.Compare(b.node.frequency, a.node.frequency), cmp.Compare(a.word, b.word))
	})
	var words []string
	for _, hit := range hits[:max(0, min(k, len(hits)))] {
		words = append(words, hit.word)
	}
	return words
}

// Remove removes the word and the nodes that only it needed; it returns false if it was absent.
func (t *Trie) Remove(word string) bool {
	if !t.Contains(word) {
		return false
	}
	n := &t.root
	n.words--
	for at, r := range word {
		child := n.children[r]
		child.words--
		if child.words == 0 { // from here on, the path led only to this word
			delete(n.children, r)
			t.nodes -= utf8.RuneCountInString(word[at:])
			return true
		}
		n = child
	}
	n.frequency = 0
	return true
}

func (t *Trie) walk(text string) *node {
	n := &t.root
	for _, r := range text {
		n = n.children[r]
		if n == nil {
			return nil
		}
	}
	return n
}
