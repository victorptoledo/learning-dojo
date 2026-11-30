package dojo.apilint;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class Stage1UrlsTest {

    /** The rules of this stage; the later stages add more, which these tests leave out. */
    private static final Set<String> RULES = Set.of("syntax", "trailing-slash", "file-extension", "kebab-case",
            "no-verbs", "plural-collections", "param-name", "nesting", "duplicate-route");

    private static List<String> lint(String... lines) {
        return ApiLinter.lint(String.join("\n", lines) + "\n").stream()
                .filter(finding -> RULES.contains(finding.rule()))
                .map(Finding::toString)
                .toList();
    }

    @Test
    void aGoodRouteHasNoUrlFindings() {
        assertEquals(List.of(), lint(
                "GET /products 200",
                "GET /products/{productId} 200 404",
                "POST /orders/{orderId}/cancellation 202 404",
                "GET /gift-cards/{cardId}/transactions/{transactionId} 200 404",
                "GET / 200"));
    }

    @Test
    void blankLinesAndCommentsAreSkipped() {
        assertEquals(List.of(), lint("# the catalog", "", "   ", "GET /products 200  # list"));
    }

    @Test
    void aMalformedLineIsASyntaxFindingAndNothingElse() {
        assertEquals(List.of(
                "line 1: syntax: expected 'METHOD /path STATUS...'",
                "line 2: syntax: expected 'METHOD /path STATUS...'",
                "line 3: syntax: expected 'METHOD /path STATUS...'",
                "line 4: syntax: expected 'METHOD /path STATUS...'",
                "line 5: syntax: expected 'METHOD /path STATUS...'"),
                lint("FETCH /products 200", "GET products 200", "GET /products", "GET /products ok", "GET /getThings 99"));
    }

    @Test
    void verbsInTheUrl() {
        assertEquals(List.of(
                "line 1: kebab-case: segment 'getProducts' is not kebab-case",
                "line 1: no-verbs: segment 'getProducts' is a verb: name the resource, let the method be the verb",
                "line 2: no-verbs: segment 'create-order' is a verb: name the resource, let the method be the verb"),
                lint("POST /getProducts 200", "POST /create-order 201"));
    }

    @Test
    void aVerbIsOnlyTheFirstWord() {
        assertEquals(List.of(), lint("GET /address-lists 200", "GET /settings 200", "GET /downloads 200"));
    }

    @Test
    void segmentsAreKebabCase() {
        assertEquals(List.of(
                "line 1: kebab-case: segment 'GiftCards' is not kebab-case",
                "line 2: kebab-case: segment 'gift_cards' is not kebab-case"),
                lint("GET /GiftCards 200", "GET /gift_cards 200"));
    }

    @Test
    void fileExtensionsInsteadOfKebabCase() {
        assertEquals(List.of("line 1: file-extension: segment 'products.json' has a file extension"),
                lint("GET /products.json 200"));
    }

    @Test
    void aTrailingSlash() {
        assertEquals(List.of("line 1: trailing-slash: the path ends with /"), lint("GET /products/ 200"));
    }

    @Test
    void parametersAreLowerCamelCase() {
        assertEquals(List.of(
                "line 1: param-name: parameter '{product_id}' is not lowerCamelCase",
                "line 2: param-name: parameter '{Id}' is not lowerCamelCase"),
                lint("GET /products/{product_id} 200 404", "GET /orders/{Id} 200 404"));
    }

    @Test
    void aSegmentThatHoldsItemsIsPlural() {
        assertEquals(List.of("line 1: plural-collections: 'product' holds items: use a plural noun"),
                lint("GET /product/{productId} 200 404"));
    }

    @Test
    void moreThanTwoParametersIsTooDeep() {
        assertEquals(List.of("line 1: nesting: nested deeper than two levels: link to the inner resource instead"),
                lint("GET /stores/{storeId}/orders/{orderId}/items/{itemId} 200 404"));
    }

    @Test
    void aRouteDefinedTwiceEvenWithOtherParameterNames() {
        assertEquals(List.of("line 3: duplicate-route: GET /products/{} is already defined on line 1"),
                lint("GET /products/{productId} 200 404", "DELETE /products/{productId} 204 404", "GET /products/{id} 200 404"));
    }

    @Test
    void findingsComeByLineThenInCheckOrder() {
        assertEquals(List.of(
                "line 1: trailing-slash: the path ends with /",
                "line 1: kebab-case: segment 'listUsers' is not kebab-case",
                "line 1: no-verbs: segment 'listUsers' is a verb: name the resource, let the method be the verb",
                "line 1: param-name: parameter '{user_id}' is not lowerCamelCase",
                "line 2: plural-collections: 'team' holds items: use a plural noun"),
                lint("GET /listUsers/{user_id}/ 200 404", "GET /team/{teamId} 200 404"));
    }

    @Test
    void aFindingPrintsItsLineRuleAndMessage() {
        assertEquals("line 7: no-verbs: x", new Finding(7, "no-verbs", "x").toString());
    }
}
