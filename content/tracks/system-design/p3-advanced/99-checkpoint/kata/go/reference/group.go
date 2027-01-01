package replicated

import (
	"math"
)

// group is the nodes of one partition and the history of its epochs.
type group struct {
	nodes  []*Node
	leader *Node
	starts []int // the position where epoch e began is at index e - 1
}

func (g *group) epoch() int { return len(g.starts) }

// survived is the highest position of an epoch that is still part of the history.
func (g *group) survived(epoch int) int {
	survived := math.MaxInt
	for _, start := range g.starts[epoch:] {
		survived = min(survived, start)
	}
	return survived
}

func (g *group) usable(node *Node) bool {
	return node.Position() <= g.survived(node.LastEpoch())
}

// followers returns the followers that are up, in list order.
func (g *group) followers() []*Node {
	var up []*Node
	for _, node := range g.nodes {
		if node != g.leader && !node.Down {
			up = append(up, node)
		}
	}
	return up
}

// seen is the position the session has seen in this partition, or ErrLostWrite.
func (g *group) seen(session *Session, partition int) (int, error) {
	token, found := session.Token(partition)
	if !found {
		return 0, nil
	}
	if token.Position > g.survived(token.Epoch) {
		return 0, ErrLostWrite
	}
	return token.Position, nil
}
