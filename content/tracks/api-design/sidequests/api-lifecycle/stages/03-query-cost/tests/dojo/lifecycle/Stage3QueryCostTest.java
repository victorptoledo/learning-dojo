package dojo.lifecycle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import dojo.lifecycle.QueryGuard.Checked;
import dojo.lifecycle.QueryGuard.Limits;
import dojo.lifecycle.QueryGuard.Query;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class Stage3QueryCostTest {

    static final Limits LIMITS = new Limits(20, 100, Set.of("status", "customer", "created"), Set.of("created", "total"),
            Map.of("customer", 1, "lines", 5, "lines.product", 10, "lines.product.supplier", 10), 2, 1000);

    @Test
    void defaultsApplyToAnEmptyQuery() {
        assertEquals(new Checked(new Query(20, Map.of(), List.of(), List.of(), 20), List.of()), QueryGuard.check(Map.of(), LIMITS));
    }

    @Test
    void aReasonableQueryIsKeptWithItsCost() {
        Checked checked = QueryGuard.check(Map.of("limit", "50", "filter[status]", "open", "filter[customer]", "c-9",
                "sort", "-created,total", "expand", "customer,lines"), LIMITS);
        assertEquals(List.of(), checked.problems());
        assertEquals(new Query(50, Map.of("customer", "c-9", "status", "open"), List.of("-created", "total"),
                List.of("customer", "lines"), 350), checked.query());
        assertEquals(List.of("customer", "status"), List.copyOf(checked.query().filters().keySet()));
    }

    @Test
    void everyProblemIsReportedByParameterName() {
        Checked checked = QueryGuard.check(Map.of("limit", "100000", "filter[email]", "a@b.example", "sort", "name,-created",
                "expand", "lines.product.supplier,invoices", "page", "400"), LIMITS);
        assertNull(checked.query());
        assertEquals(List.of(
                "expand: lines.product.supplier is deeper than 2",
                "expand: unknown relation invoices",
                "filter[email]: not filterable (indexed fields: created, customer, status)",
                "limit: at most 100",
                "page: unknown parameter",
                "sort: cannot sort by name"), checked.problems());
        assertEquals(List.of("limit: must be a positive integer"), QueryGuard.check(Map.of("limit", "0"), LIMITS).problems());
        assertEquals(List.of("limit: must be a positive integer"), QueryGuard.check(Map.of("limit", "-5"), LIMITS).problems());
        assertEquals(List.of("limit: must be a positive integer"), QueryGuard.check(Map.of("limit", "99999999999"), LIMITS).problems());
    }

    @Test
    void theCostLimitStopsWideAndDeepQueries() {
        Checked wide = QueryGuard.check(Map.of("limit", "100", "expand", "lines,lines.product"), LIMITS);
        assertNull(wide.query());
        assertEquals(List.of("cost 1600 is over the limit of 1000 (ask for fewer items or expand less)"), wide.problems());
        assertEquals(1000, QueryGuard.check(Map.of("limit", "100", "expand", "lines,customer,customer,customer,customer"), LIMITS)
                .query().cost());
        assertEquals(992, QueryGuard.check(Map.of("limit", "62", "expand", "lines,lines.product"), LIMITS).query().cost());
    }

    @Test
    void problemsBecomeOneProblemDetailsResponse() {
        Response response = QueryGuard.problem(List.of("limit: at most 100", "filter[\"x\"]: not filterable"));
        assertEquals(400, response.status());
        assertEquals("application/problem+json", response.headers().get("Content-Type"));
        assertEquals("{\"type\":\"https://api.dojo.example/problems/invalid-query\",\"title\":\"The query is not allowed\","
                + "\"status\":400,\"errors\":[\"limit: at most 100\",\"filter[\\\"x\\\"]: not filterable\"]}", response.body());
    }
}
