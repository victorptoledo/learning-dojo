package access

import (
	"strings"
)

// RelationGraph holds Zanzibar-style relation tuples "object#relation@subject", where a subject is
// a user ("user:ana") or a userset ("group:eng#member"), and a fixed schema: editor = direct
// editors + owners; viewer = direct viewers + editors + viewers of each parent.
type RelationGraph struct {
	subjects map[userset]map[string]bool
}

type userset struct{ object, relation string }

func NewRelationGraph() *RelationGraph {
	return &RelationGraph{map[userset]map[string]bool{}}
}

func (g *RelationGraph) Write(object, relation, subject string) {
	key := userset{object, relation}
	if g.subjects[key] == nil {
		g.subjects[key] = map[string]bool{}
	}
	g.subjects[key][subject] = true
}

func (g *RelationGraph) Delete(object, relation, subject string) {
	delete(g.subjects[userset{object, relation}], subject)
}

// Check tells whether the user has the relation on the object.
func (g *RelationGraph) Check(object, relation, user string) bool {
	return g.check(userset{object, relation}, user, map[userset]bool{})
}

func (g *RelationGraph) check(set userset, user string, visited map[userset]bool) bool {
	if visited[set] {
		return false
	}
	visited[set] = true
	if g.subjects[set][user] {
		return true
	}
	for subject := range g.subjects[set] {
		object, relation, ok := strings.Cut(subject, "#")
		if ok && g.check(userset{object, relation}, user, visited) {
			return true
		}
	}
	switch set.relation {
	case "editor":
		return g.check(userset{set.object, "owner"}, user, visited)
	case "viewer":
		if g.check(userset{set.object, "editor"}, user, visited) {
			return true
		}
		for parent := range g.subjects[userset{set.object, "parent"}] {
			if g.check(userset{parent, "viewer"}, user, visited) {
				return true
			}
		}
	}
	return false
}
