package ranges

// Update adds Delta to every position of [Lo, Hi).
type Update struct {
	Lo, Hi, Delta int
}
