package dojo.lifecycle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.lifecycle.Release.Bump;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2ReleaseTest {

    static final Change REMOVED = new Change("operation-removed", "DELETE /orders/{id}", true);
    static final Change ADDED = new Change("operation-added", "POST /orders", false);
    static final Change FIELD = new Change("field-added", "GET /orders field currency", false);
    static final Change LOOSER = new Change("param-now-optional", "GET /orders param q", false);

    @Test
    void theBumpFollowsTheWorstChange() {
        assertEquals(Bump.MAJOR, Release.requiredBump(List.of(ADDED, REMOVED)));
        assertEquals(Bump.MINOR, Release.requiredBump(List.of(LOOSER, FIELD)));
        assertEquals(Bump.PATCH, Release.requiredBump(List.of(LOOSER)));
        assertEquals(Bump.PATCH, Release.requiredBump(List.of()));
    }

    @Test
    void nextVersion() {
        assertEquals("3.0.0", Release.next("2.7.1", List.of(REMOVED)));
        assertEquals("2.8.0", Release.next("2.7.1", List.of(ADDED)));
        assertEquals("2.7.2", Release.next("2.7.1", List.of(LOOSER)));
        assertEquals("1.10.0", Release.next("1.9.4", List.of(FIELD)));
        assertThrows(IllegalArgumentException.class, () -> Release.next("2.7", List.of()));
        assertThrows(IllegalArgumentException.class, () -> Release.next("v2.7.1", List.of()));
    }

    @Test
    void changelogGroupsTheChanges() {
        assertEquals("""
                ## 3.0.0

                ### Breaking
                - DELETE /orders/{id}: operation-removed

                ### Added
                - POST /orders: operation-added
                - GET /orders field currency: field-added

                ### Changed
                - GET /orders param q: param-now-optional
                """, Release.changelog("3.0.0", List.of(ADDED, REMOVED, FIELD, LOOSER)));
    }

    @Test
    void emptySectionsAreLeftOut() {
        assertEquals("## 2.8.0\n\n### Added\n- POST /orders: operation-added\n", Release.changelog("2.8.0", List.of(ADDED)));
        assertEquals("## 2.7.2\n\nNo changes to the contract.\n", Release.changelog("2.7.2", List.of()));
    }

    @Test
    void endToEndFromTwoDescriptions() {
        List<Operation> before = List.of(Stage1DiffTest.LIST_V1, Stage1DiffTest.DELETE_V1);
        List<Operation> after = List.of(Stage1DiffTest.LIST_V1);
        List<Change> changes = ApiDiff.diff(before, after);
        assertEquals("2.0.0", Release.next("1.4.0", changes));
    }
}
