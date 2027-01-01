package access_test

import (
	"testing"

	"dojo/access"
)

func wantCheck(t *testing.T, graph *access.RelationGraph, want bool, object, relation, user string) {
	t.Helper()
	if got := graph.Check(object, relation, user); got != want {
		t.Errorf("%s#%s@%s: %v, want %v", object, relation, user, got, want)
	}
}

func TestOwnersAreEditorsAndEditorsAreViewersButNotTheReverse(t *testing.T) {
	graph := access.NewRelationGraph()
	graph.Write("document:roadmap", "owner", "user:ana")
	graph.Write("document:roadmap", "viewer", "user:carl")
	for _, relation := range []string{"owner", "editor", "viewer"} {
		wantCheck(t, graph, true, "document:roadmap", relation, "user:ana")
	}
	wantCheck(t, graph, false, "document:roadmap", "editor", "user:carl")
	wantCheck(t, graph, false, "document:roadmap", "viewer", "user:zoe")
}

func TestGroupMembersGetWhatTheGroupGets(t *testing.T) {
	graph := access.NewRelationGraph()
	graph.Write("group:eng", "member", "user:bob")
	graph.Write("document:spec", "editor", "group:eng#member")
	wantCheck(t, graph, true, "document:spec", "editor", "user:bob")
	wantCheck(t, graph, true, "document:spec", "viewer", "user:bob")
	wantCheck(t, graph, false, "document:spec", "owner", "user:bob")
}

func TestViewersOfAParentFolderViewItsDocumentsThroughNestedFolders(t *testing.T) {
	graph := access.NewRelationGraph()
	graph.Write("group:eng", "member", "user:bob")
	graph.Write("folder:company", "viewer", "group:eng#member")
	graph.Write("folder:plans", "parent", "folder:company")
	graph.Write("document:roadmap", "parent", "folder:plans")
	wantCheck(t, graph, true, "document:roadmap", "viewer", "user:bob")
	wantCheck(t, graph, false, "document:roadmap", "editor", "user:bob") // parents pass on viewing only
}

func TestCyclesInTheDataTerminate(t *testing.T) {
	graph := access.NewRelationGraph()
	graph.Write("folder:a", "parent", "folder:b")
	graph.Write("folder:b", "parent", "folder:a")
	graph.Write("group:x", "member", "group:y#member")
	graph.Write("group:y", "member", "group:x#member")
	wantCheck(t, graph, false, "folder:a", "viewer", "user:ana")
	wantCheck(t, graph, false, "group:x", "member", "user:ana")
	graph.Write("folder:b", "viewer", "user:ana")
	wantCheck(t, graph, true, "folder:a", "viewer", "user:ana")
}

func TestDeletingATupleRevokesAccess(t *testing.T) {
	graph := access.NewRelationGraph()
	graph.Write("group:eng", "member", "user:bob")
	graph.Write("document:spec", "viewer", "group:eng#member")
	graph.Delete("group:eng", "member", "user:bob")
	graph.Delete("group:other", "member", "user:bob")
	wantCheck(t, graph, false, "document:spec", "viewer", "user:bob")
}
