package autocomplete

// Trie holds searched words with their frequencies, and answers questions about prefixes.
type Trie struct{}

// New returns an empty trie.
func New() *Trie {
	panic("todo new")
}

// Add adds searches of the word.
func (t *Trie) Add(word string, times int) error {
	panic("todo add")
}

// Frequency is how often the word was added, 0 if it is absent.
func (t *Trie) Frequency(word string) int {
	panic("todo frequency")
}

// Contains tells whether the word is stored.
func (t *Trie) Contains(word string) bool {
	panic("todo contains")
}

// Len is the number of distinct words.
func (t *Trie) Len() int {
	panic("todo len")
}

// NodeCount is the number of nodes, not counting the root.
func (t *Trie) NodeCount() int {
	panic("todo node count")
}

// CountWithPrefix is the number of distinct words that start with the prefix.
func (t *Trie) CountWithPrefix(prefix string) int {
	panic("todo count with prefix")
}

// Suggest returns at most k words with the prefix, the most frequent first, then alphabetical.
func (t *Trie) Suggest(prefix string, k int) []string {
	panic("todo suggest")
}

// Remove removes the word and the nodes that only it needed; it returns false if it was absent.
func (t *Trie) Remove(word string) bool {
	panic("todo remove")
}
