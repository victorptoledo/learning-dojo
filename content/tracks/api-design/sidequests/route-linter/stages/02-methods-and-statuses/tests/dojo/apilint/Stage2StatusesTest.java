package dojo.apilint;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2StatusesTest {

    private static List<String> lint(String... lines) {
        return ApiLinter.lint(String.join("\n", lines) + "\n").stream().map(Finding::toString).toList();
    }

    @Test
    void aWellDesignedCatalogIsClean() {
        assertEquals(List.of(), lint(
                "GET /products 200 400 problem paged",
                "POST /products 201 400 409 problem",
                "GET /products/{productId} 200 404 problem",
                "PUT /products/{productId} 200 400 404 problem",
                "DELETE /products/{productId} 204 404 problem",
                "POST /orders/{orderId}/cancellation 202 404 409 problem"));
    }

    @Test
    void flagsComeAfterTheStatuses() {
        assertEquals(List.of("line 1: syntax: expected 'METHOD /path STATUS...'",
                "line 2: syntax: expected 'METHOD /path STATUS...'",
                "line 3: syntax: expected 'METHOD /path STATUS...'"),
                lint("GET /products paged 200", "GET /products 200 paged 400", "GET /products 200 cached"));
    }

    @Test
    void everyRouteSaysWhatHappensWhenItWorks() {
        assertEquals(List.of(
                "line 1: success: no 2xx status: what does the client get when it works?",
                "line 1: problem-details: error statuses must be problem details: add the problem flag"),
                lint("PATCH /settings 400"));
    }

    @Test
    void getAnswers200() {
        assertEquals(List.of("line 1: get-status: GET must answer 200"), lint("GET /health 204"));
    }

    @Test
    void postToACollectionCreates() {
        assertEquals(List.of("line 1: post-create: POST to a collection should answer 201 Created"),
                lint("POST /products 200"));
    }

    @Test
    void anActionIsNotACollection() {
        assertEquals(List.of(), lint("POST /orders/{orderId}/cancellation 202 404 problem"));
    }

    @Test
    void deleteAnswers204Or200Or202() {
        assertEquals(List.of("line 1: delete-status: DELETE should answer 204, 200 or 202"),
                lint("DELETE /sessions/current 201"));
        assertEquals(List.of(), lint("DELETE /sessions/current 200", "DELETE /exports/current 202"));
    }

    @Test
    void aParameterMeansTheItemMayNotExist() {
        assertEquals(List.of("line 1: not-found: a route with a {parameter} must declare 404"),
                lint("GET /products/{productId} 200"));
    }

    @Test
    void errorsAreProblemDetails() {
        assertEquals(List.of("line 1: problem-details: error statuses must be problem details: add the problem flag"),
                lint("PUT /profile 200 400 500"));
    }

    @Test
    void collectionsArePaged() {
        assertEquals(List.of("line 1: pagination: a GET on a collection must be paged: add the paged flag"),
                lint("GET /orders 200"));
        assertEquals(List.of(), lint("GET /orders/{orderId}/summary 200 404 problem"));
    }

    @Test
    void urlRulesThenTheDuplicateThenStatusRules() {
        assertEquals(List.of(
                "line 1: kebab-case: segment 'Orders' is not kebab-case",
                "line 1: pagination: a GET on a collection must be paged: add the paged flag",
                "line 2: kebab-case: segment 'Orders' is not kebab-case",
                "line 2: duplicate-route: GET /Orders is already defined on line 1",
                "line 2: pagination: a GET on a collection must be paged: add the paged flag"),
                lint("GET /Orders 200", "GET /Orders 200"));
    }
}
