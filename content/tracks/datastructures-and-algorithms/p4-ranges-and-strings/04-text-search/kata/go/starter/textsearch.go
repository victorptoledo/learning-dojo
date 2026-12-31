package textsearch

// PrefixFunction gives, for each prefix of p, the length of its longest proper prefix that is
// also its suffix.
func PrefixFunction(p string) []int {
	panic("todo prefix function")
}

// FindAll returns every start of the pattern in the text, overlapping matches included, in order.
func FindAll(text, pattern string) ([]int, error) {
	panic("todo find all")
}

// SmallestPeriod is the smallest p such that s is its first p bytes repeated; 0 for "".
func SmallestPeriod(s string) int {
	panic("todo smallest period")
}

// CountAll tells how often each pattern occurs in the text; all patterns have the same,
// positive length.
func CountAll(text string, patterns []string) (map[string]int, error) {
	panic("todo count all")
}

// LongestRepeated is the longest substring that occurs at least twice, the earliest one on ties.
func LongestRepeated(s string) string {
	panic("todo longest repeated")
}
