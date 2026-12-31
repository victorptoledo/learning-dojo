// Package kitchen shares work between goroutines.
package kitchen

// Cook prepares every order with at most cooks calls at once; dishes[i] is for orders[i].
func Cook(orders []string, cooks int, prepare func(string) string) []string {
	panic("todo: write Cook")
}

// Merge sends the values of every source on one channel and closes it after the last one.
func Merge[T any](sources ...<-chan T) <-chan T {
	panic("todo: write Merge")
}
