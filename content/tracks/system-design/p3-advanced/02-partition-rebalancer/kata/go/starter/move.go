package partitions

// Move is one partition changing owner.
type Move struct {
	Partition int
	From, To  string
}
