package orders_test

import (
	"maps"
	"net/http"
	"net/url"
	"regexp"
	"slices"
	"strings"
	"testing"

	"dojo/orders"
)

func newAPI() http.Handler { return orders.NewHandler(orders.NewStore()) }

func wantIDs(t *testing.T, query string, want ...int) {
	t.Helper()
	page := send(t, newAPI(), "GET", "/orders?"+query, "").wantStatus(200)
	items, ok := page.at("items").([]any)
	if !ok {
		t.Fatalf("?%s has no items: %s", query, page.Body)
	}
	got := []int{}
	for i := range items {
		id, _ := page.at("items", i, "id").(float64)
		got = append(got, int(id))
	}
	if !slices.Equal(got, want) {
		t.Errorf("?%s gives the orders %v, want %v", query, got, want)
	}
}

func (a answer) wantProblem(status int, kind string) answer {
	a.t.Helper()
	a.wantStatus(status).wantHeader("Content-Type", "application/problem+json")
	return a.want(status, "status").want("https://api.dojo.example/problems/"+kind, "type")
}

var linkPattern = regexp.MustCompile(`<([^>]+)>;\s*rel="(\w+)"`)

// links maps each rel to the query of its URL, encoded with its names in order.
func links(t *testing.T, query string) map[string]string {
	t.Helper()
	header := send(t, newAPI(), "GET", "/orders?"+query, "").Header().Get("Link")
	found := map[string]string{}
	for _, link := range linkPattern.FindAllStringSubmatch(header, -1) {
		target, err := url.Parse(link[1])
		if err != nil {
			t.Fatal(err)
		}
		found[link[2]] = target.Query().Encode()
	}
	return found
}

func wantLinks(t *testing.T, query string, want map[string]string) {
	t.Helper()
	if got := links(t, query); !maps.Equal(got, want) {
		t.Errorf("?%s has the links %v, want %v", query, got, want)
	}
}

func TestTheDefaultPageIsPage1Of10ByIDWithTotals(t *testing.T) {
	wantIDs(t, "", 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
	send(t, newAPI(), "GET", "/orders", "").want(1, "page").want(10, "size").want(30, "totalItems").want(3, "totalPages")
}

func TestTheCollectionIsFilteredByStatusAndCustomer(t *testing.T) {
	shipped := send(t, newAPI(), "GET", "/orders?status=SHIPPED", "").want(8, "totalItems").want(1, "totalPages")
	for i := range 8 {
		shipped.want("SHIPPED", "items", i, "status")
	}
	wantIDs(t, "status=SHIPPED&customer=cust-1", 6, 18, 30)
	wantIDs(t, "customer=nobody")
}

func TestSortsByEveryKeyThenByID(t *testing.T) {
	wantIDs(t, "status=SHIPPED&sort=-createdAt&size=3", 2, 10, 18)
	wantIDs(t, "status=SHIPPED&sort=-createdAt&size=3&page=2", 26, 6, 14)
	wantIDs(t, "status=SHIPPED&sort=-createdAt&size=3&page=3", 22, 30)
	wantIDs(t, "status=SHIPPED&sort=totalCents,-id", 30, 10, 26, 6, 22, 2, 18, 14)
	wantIDs(t, "status=SHIPPED&sort=-totalCents", 14, 18, 2, 22, 6, 26, 10, 30)
}

func TestAPagePastTheEndIsAnEmptyPageNotAnError(t *testing.T) {
	wantIDs(t, "status=SHIPPED&size=5&page=7")
	send(t, newAPI(), "GET", "/orders?status=SHIPPED&size=5&page=7", "").want(8, "totalItems").want(2, "totalPages")
}

func TestTheLinksPointToTheNeighboursAndKeepTheFilters(t *testing.T) {
	wantLinks(t, "status=PAID&size=3&page=2", map[string]string{
		"first": "page=1&size=3&status=PAID",
		"prev":  "page=1&size=3&status=PAID",
		"next":  "page=3&size=3&status=PAID",
		"last":  "page=3&size=3&status=PAID",
	})
}

func TestTheLastPageHasNoNextLinkAndTheFirstNoPrev(t *testing.T) {
	wantLinks(t, "status=PAID&size=3&page=3", map[string]string{
		"first": "page=1&size=3&status=PAID", "prev": "page=2&size=3&status=PAID", "last": "page=3&size=3&status=PAID",
	})
	wantLinks(t, "status=PAID&size=3", map[string]string{
		"first": "page=1&size=3&status=PAID", "next": "page=2&size=3&status=PAID", "last": "page=3&size=3&status=PAID",
	})
}

func TestBadQueryParametersAre400ProblemsNamingTheParameter(t *testing.T) {
	for query, parameter := range map[string]string{
		"sort=price": "sort", "sort=-secret": "sort", "size=101": "size", "size=0": "size", "page=0": "page", "status=LOST": "status",
	} {
		t.Run(query, func(t *testing.T) {
			send(t, newAPI(), "GET", "/orders?"+query, "").wantProblem(400, "invalid-parameter").
				want("Invalid query parameter", "title").
				want(parameter, "parameter")
		})
	}
	send(t, newAPI(), "GET", "/orders?page=two", "").wantStatus(400)
}

func TestOneOrderAndAMissingOne(t *testing.T) {
	send(t, newAPI(), "GET", "/orders/7", "").wantStatus(200).
		want(7, "id").want("cust-2", "customer").want(2000, "totalCents")
	send(t, newAPI(), "GET", "/orders/999999", "").wantProblem(404, "order-not-found").
		want("Order not found", "title").
		want("order 999999 does not exist", "detail").
		want("/orders/999999", "instance")
}

func TestPlacingAnOrderIs201WithLocation(t *testing.T) {
	api := newAPI()
	placed := send(t, api, "POST", "/orders", `{"customer": "cust-9", "totalCents": 4200}`).wantStatus(201)
	placed.want("PENDING", "status")
	if location := placed.Header().Get("Location"); !strings.HasSuffix(location, "/orders/31") {
		t.Errorf("Location: %q", location)
	}
	send(t, api, "GET", "/orders/31", "").want("cust-9", "customer")
}

func TestAnInvalidOrderIsA400ValidationProblem(t *testing.T) {
	send(t, newAPI(), "POST", "/orders", `{"customer": " ", "totalCents": 0}`).wantProblem(400, "validation-error").
		want("Invalid request", "title").
		want("the request has 2 invalid fields", "detail").
		want("#/customer", "errors", 0, "pointer").
		want("#/totalCents", "errors", 1, "pointer")
}

func TestCancellingIsAStateChangeOnItsOwnResourceAndCanBeRepeated(t *testing.T) {
	api := newAPI()
	for range 2 {
		send(t, api, "POST", "/orders/1/cancellation", "").wantStatus(200).want("CANCELLED", "status")
	}
	send(t, api, "GET", "/orders/1", "").want("CANCELLED", "status")
}

func TestAShippedOrderCannotBeCancelled(t *testing.T) {
	api := newAPI()
	send(t, api, "POST", "/orders/2/cancellation", "").wantProblem(409, "order-not-cancellable").
		want("Order cannot be cancelled", "title").
		want("order 2 is SHIPPED and can no longer be cancelled", "detail")
	send(t, api, "GET", "/orders/2", "").want("SHIPPED", "status")
}
