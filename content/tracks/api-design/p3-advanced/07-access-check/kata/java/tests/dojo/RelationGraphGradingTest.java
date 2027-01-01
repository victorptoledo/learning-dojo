package dojo;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class RelationGraphGradingTest {
    final RelationGraph graph = new RelationGraph();

    @Test
    void owners_are_editors_and_editors_are_viewers_but_not_the_reverse() {
        graph.write("document:roadmap", "owner", "user:ana");
        graph.write("document:roadmap", "viewer", "user:carl");
        assertTrue(graph.check("document:roadmap", "owner", "user:ana"));
        assertTrue(graph.check("document:roadmap", "editor", "user:ana"));
        assertTrue(graph.check("document:roadmap", "viewer", "user:ana"));
        assertFalse(graph.check("document:roadmap", "editor", "user:carl"));
        assertFalse(graph.check("document:roadmap", "viewer", "user:zoe"));
    }

    @Test
    void group_members_get_what_the_group_gets() {
        graph.write("group:eng", "member", "user:bob");
        graph.write("document:spec", "editor", "group:eng#member");
        assertTrue(graph.check("document:spec", "editor", "user:bob"));
        assertTrue(graph.check("document:spec", "viewer", "user:bob"));
        assertFalse(graph.check("document:spec", "owner", "user:bob"));
    }

    @Test
    void viewers_of_a_parent_folder_view_its_documents_through_nested_folders() {
        graph.write("group:eng", "member", "user:bob");
        graph.write("folder:company", "viewer", "group:eng#member");
        graph.write("folder:plans", "parent", "folder:company");
        graph.write("document:roadmap", "parent", "folder:plans");
        assertTrue(graph.check("document:roadmap", "viewer", "user:bob"));
        assertFalse(graph.check("document:roadmap", "editor", "user:bob"), "parents pass on viewing only");
    }

    @Test
    void cycles_in_the_data_terminate() {
        graph.write("folder:a", "parent", "folder:b");
        graph.write("folder:b", "parent", "folder:a");
        graph.write("group:x", "member", "group:y#member");
        graph.write("group:y", "member", "group:x#member");
        assertFalse(graph.check("folder:a", "viewer", "user:ana"));
        assertFalse(graph.check("group:x", "member", "user:ana"));
        graph.write("folder:b", "viewer", "user:ana");
        assertTrue(graph.check("folder:a", "viewer", "user:ana"));
    }

    @Test
    void deleting_a_tuple_revokes_access() {
        graph.write("group:eng", "member", "user:bob");
        graph.write("document:spec", "viewer", "group:eng#member");
        graph.delete("group:eng", "member", "user:bob");
        assertFalse(graph.check("document:spec", "viewer", "user:bob"));
    }
}
