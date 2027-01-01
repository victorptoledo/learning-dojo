package access

// RelationGraph holds Zanzibar-style relation tuples "object#relation@subject", where a subject is
// a user ("user:ana") or a userset ("group:eng#member"), and a fixed schema: editor = direct
// editors + owners; viewer = direct viewers + editors + viewers of each parent.
type RelationGraph struct {
}

func NewRelationGraph() *RelationGraph {
	return &RelationGraph{}
}

func (g *RelationGraph) Write(object, relation, subject string) {
	panic("todo ")
}

func (g *RelationGraph) Delete(object, relation, subject string) {
	panic("todo ")
}

// Check tells whether the user has the relation on the object.
func (g *RelationGraph) Check(object, relation, user string) bool {
	panic("todo ")
}
