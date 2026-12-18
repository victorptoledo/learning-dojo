package dojo.lifecycle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage1DiffTest {

    static Field req(String name, String type) {
        return new Field(name, type, true);
    }

    static Field opt(String name, String type) {
        return new Field(name, type, false);
    }

    static final Operation LIST_V1 = new Operation("GET", "/orders",
            List.of(opt("limit", "integer"), opt("status", "string")),
            List.of(req("id", "string"), req("total", "integer"), opt("note", "string")));
    static final Operation GET_V1 = new Operation("GET", "/orders/{id}", List.of(req("id", "string")), List.of(req("id", "string")));
    static final Operation DELETE_V1 = new Operation("DELETE", "/orders/{id}", List.of(req("id", "string")), List.of());

    static String show(List<Change> changes) {
        return String.join("\n", changes.stream().map(c -> (c.breaking() ? "! " : "+ ") + c.kind() + " " + c.where()).toList());
    }

    @Test
    void noChanges() {
        assertEquals(List.of(), ApiDiff.diff(List.of(LIST_V1, GET_V1), List.of(GET_V1, LIST_V1)));
    }

    @Test
    void operationsAddedAndRemoved() {
        Operation create = new Operation("POST", "/orders", List.of(), List.of());
        assertEquals("""
                ! operation-removed DELETE /orders/{id}
                + operation-added POST /orders""", show(ApiDiff.diff(List.of(LIST_V1, DELETE_V1), List.of(LIST_V1, create))));
    }

    @Test
    void requestParameters() {
        Operation after = new Operation("GET", "/orders",
                List.of(req("limit", "string"), req("region", "string"), opt("cursor", "string")),
                LIST_V1.response());
        assertEquals("""
                + param-added GET /orders param cursor
                ! param-now-required GET /orders param limit
                ! param-type-changed GET /orders param limit
                ! param-added-required GET /orders param region
                + param-removed GET /orders param status""", show(ApiDiff.diff(List.of(LIST_V1), List.of(after))));
    }

    @Test
    void loosenedParametersAreSafe() {
        Operation before = new Operation("GET", "/x", List.of(req("q", "string")), List.of());
        Operation after = new Operation("GET", "/x", List.of(opt("q", "string")), List.of());
        assertEquals("+ param-now-optional GET /x param q", show(ApiDiff.diff(List.of(before), List.of(after))));
    }

    @Test
    void responseFields() {
        Operation after = new Operation("GET", "/orders", LIST_V1.params(),
                List.of(opt("id", "string"), req("total", "string"), req("note", "string"), opt("currency", "string")));
        assertEquals("""
                + field-added GET /orders field currency
                ! field-now-optional GET /orders field id
                + field-now-required GET /orders field note
                ! field-type-changed GET /orders field total""", show(ApiDiff.diff(List.of(LIST_V1), List.of(after))));
    }

    @Test
    void aRemovedFieldBreaksClients() {
        Operation after = new Operation("GET", "/orders/{id}", GET_V1.params(), List.of());
        assertEquals(List.of(new Change("field-removed", "GET /orders/{id} field id", true)),
                ApiDiff.diff(List.of(GET_V1), List.of(after)));
    }

    @Test
    void duplicateOperationsAreRefused() {
        assertThrows(IllegalArgumentException.class, () -> ApiDiff.diff(List.of(GET_V1, GET_V1), List.of()));
    }
}
