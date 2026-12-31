// Package birds counts the birds of a walk.
package birds

// Sighting is a bird and how many times it was seen.
type Sighting struct {
	Bird  string
	Count int
}

// Rank counts each bird, most seen first and equal counts in alphabetical order.
func Rank(birds []string) []Sighting {
	panic("todo: write Rank")
}

// Runs packs equal neighbours together, in order.
func Runs(birds []string) []Sighting {
	panic("todo: write Runs")
}

// Without returns a new slice with every bird but name.
func Without(birds []string, name string) []string {
	panic("todo: write Without")
}
