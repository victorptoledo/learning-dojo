package catalog_test

import (
	"net/http"
	"strings"
	"testing"

	"dojo/catalog"
)

const rake = `{"name": "Rake", "category": "garden", "priceCents": 999}`

func newCatalog() http.Handler {
	return catalog.NewHandler(catalog.NewStore())
}

func wantNames(t *testing.T, got answer, want ...string) {
	t.Helper()
	list, _ := got.wantStatus(200).json().([]any)
	if len(list) != len(want) {
		t.Fatalf("%d products, want %q; body: %s", len(list), want, got.Body)
	}
	for i, name := range want {
		got.want(name, i, "name")
	}
}

func TestTheCollectionListsEveryProductByID(t *testing.T) {
	list := send(t, newCatalog(), "GET", "/products", "")
	wantNames(t, list, "Kettle", "Toaster", "Desk lamp")
	list.want(1, 0, "id").want(3, 2, "id")
}

func TestTheCollectionIsFilteredWithAQueryParameter(t *testing.T) {
	wantNames(t, send(t, newCatalog(), "GET", "/products?category=kitchen", ""), "Kettle", "Toaster")
	nothing := send(t, newCatalog(), "GET", "/products?category=no-such-category", "").wantStatus(200)
	if body := strings.TrimSpace(nothing.Body.String()); body != "[]" {
		t.Errorf("an empty category is %s, want []", body)
	}
}

func TestOneProductIsReadByItsID(t *testing.T) {
	send(t, newCatalog(), "GET", "/products/3", "").wantStatus(200).
		want(3, "id").want("Desk lamp", "name").want("lighting", "category").want(1999, "priceCents")
}

func TestAnUnknownProductIs404Not200WithAnErrorFlag(t *testing.T) {
	send(t, newCatalog(), "GET", "/products/987654", "").wantStatus(404)
}

func TestCreatingAnswers201WithTheLocationOfTheNewResource(t *testing.T) {
	handler := newCatalog()
	created := send(t, handler, "POST", "/products", rake).wantStatus(201).want(4, "id").want("Rake", "name")
	location := created.Header().Get("Location")
	if !strings.HasPrefix(location, "http") || !strings.HasSuffix(location, "/products/4") {
		t.Fatalf("Location: %q, want the absolute URL of product 4", location)
	}
	send(t, handler, "GET", location, "").wantStatus(200).want("Rake", "name")
}

func TestInvalidInputIs400AndStoresNothing(t *testing.T) {
	handler := newCatalog()
	for _, body := range []string{
		`{"name": "", "category": "garden", "priceCents": 1}`,
		`{"name": "Rake", "category": "  ", "priceCents": 1}`,
		`{"name": "Rake", "category": "garden", "priceCents": -1}`,
		`{"name": "Rake", "category": "garden"}`,
		`{}`,
	} {
		send(t, handler, "POST", "/products", body).wantStatus(400)
	}
	wantNames(t, send(t, handler, "GET", "/products", ""), "Kettle", "Toaster", "Desk lamp")
}

func TestPutReplacesTheWholeProduct(t *testing.T) {
	handler := newCatalog()
	replacement := `{"name": "Whistling kettle", "category": "tea", "priceCents": 0}`
	send(t, handler, "PUT", "/products/1", replacement).wantStatus(200).want(1, "id").want("tea", "category")
	send(t, handler, "GET", "/products/1", "").want("Whistling kettle", "name").want(0, "priceCents")
}

func TestPutIsAFullReplacementSoAMissingFieldIs400(t *testing.T) {
	handler := newCatalog()
	send(t, handler, "PUT", "/products/1", `{"name": "Whistling kettle"}`).wantStatus(400)
	send(t, handler, "GET", "/products/1", "").want("Kettle", "name")
}

func TestPutOnAnUnknownProductIs404AndCreatesNothing(t *testing.T) {
	handler := newCatalog()
	send(t, handler, "PUT", "/products/987654", rake).wantStatus(404)
	send(t, handler, "GET", "/products/987654", "").wantStatus(404)
}

func TestDeleteAnswers204AndTheProductIsGone(t *testing.T) {
	handler := newCatalog()
	if deleted := send(t, handler, "DELETE", "/products/2", "").wantStatus(204); deleted.Body.Len() > 0 {
		t.Errorf("the body is %s, want none", deleted.Body)
	}
	send(t, handler, "GET", "/products/2", "").wantStatus(404)
	send(t, handler, "DELETE", "/products/2", "").wantStatus(404)
}

func TestAMethodTheCollectionDoesNotSupportIs405(t *testing.T) {
	send(t, newCatalog(), "DELETE", "/products", "").wantStatus(405)
}

func TestTheRPCStyleEndpointsAreGone(t *testing.T) {
	for _, path := range []string{"/getProducts", "/createProduct", "/deleteProduct"} {
		send(t, newCatalog(), "POST", path, rake).wantStatus(404)
	}
}
