package replicated

// Failover is what a failover did: who leads now, in which epoch, and how many acknowledged
// writes were lost.
type Failover struct {
	Partition            int
	OldLeader, NewLeader string
	Epoch, LostWrites    int
}
