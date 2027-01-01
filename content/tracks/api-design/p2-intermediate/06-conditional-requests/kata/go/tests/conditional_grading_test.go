package documents_test

import (
	"fmt"
	"net/http"
	"regexp"
	"strings"
	"testing"

	"dojo/documents"
)

const (
	readme = "/documents/readme"
	seeded = "Wed, 01 Apr 2026 12:00:00 GMT"
)

func newAPI() http.Handler { return documents.NewHandler(documents.NewStore()) }

func (a answer) etag() string { return a.Header().Get("ETag") }

func (a answer) wantProblem(status int, kind string) {
	a.t.Helper()
	a.wantStatus(status).
		wantHeader("Content-Type", "application/problem+json").
		want("https://api.dojo.example/problems/"+kind, "type")
}

// create returns the path and the ETag of a new document.
func create(t *testing.T, api http.Handler) (path, etag string) {
	t.Helper()
	created := send(t, api, "POST", "/documents", `{"title": "Plan", "body": "first draft"}`).wantStatus(201)
	if created.etag() == "" {
		t.Fatal("a new document has no ETag")
	}
	return created.Header().Get("Location"), created.etag()
}

func replace(t *testing.T, api http.Handler, path, ifMatch, title string) answer {
	t.Helper()
	body := fmt.Sprintf(`{"title": %q, "body": "edited"}`, title)
	if ifMatch == "" {
		return send(t, api, "PUT", path, body)
	}
	return send(t, api, "PUT", path, body, "If-Match", ifMatch)
}

func TestAReadCarriesAStrongETagLastModifiedAndARevalidatePolicy(t *testing.T) {
	read := send(t, newAPI(), "GET", readme, "").wantStatus(200).
		wantHeader("Last-Modified", seeded).want("README", "title")
	if !regexp.MustCompile(`^"[^"]+"$`).MatchString(read.etag()) {
		t.Errorf("ETag: %s", read.etag())
	}
	if policy := read.Header().Get("Cache-Control"); !strings.Contains(policy, "no-cache") {
		t.Errorf("Cache-Control: %q", policy)
	}
}

func TestIfNoneMatchWithTheCurrentETagIsA304WithoutABody(t *testing.T) {
	api := newAPI()
	first := send(t, api, "GET", readme, "").wantStatus(200)
	again := send(t, api, "GET", readme, "", "If-None-Match", first.etag()).wantStatus(304)
	for _, name := range []string{"ETag", "Last-Modified", "Cache-Control"} {
		again.wantHeader(name, first.Header().Get(name))
	}
	if again.Body.Len() != 0 {
		t.Errorf("a 304 has the body %s", again.Body)
	}
}

func TestIfNoneMatchTakesListsWeakTagsAndAStar(t *testing.T) {
	api := newAPI()
	etag := send(t, api, "GET", readme, "").etag()
	for _, tags := range []string{`"nope", ` + etag, "W/" + etag, "*"} {
		send(t, api, "GET", readme, "", "If-None-Match", tags).wantStatus(304)
	}
	send(t, api, "GET", readme, "", "If-None-Match", `"nope"`).wantStatus(200).want("readme", "id")
}

func TestIfModifiedSinceWorksWhenThereIsNoIfNoneMatch(t *testing.T) {
	api := newAPI()
	send(t, api, "GET", readme, "", "If-Modified-Since", seeded).wantStatus(304)
	send(t, api, "GET", readme, "", "If-Modified-Since", "Tue, 31 Mar 2026 12:00:00 GMT").wantStatus(200)
	send(t, api, "GET", readme, "", "If-Modified-Since", seeded, "If-None-Match", `"nope"`).wantStatus(200)
}

func TestAChangeWithoutIfMatchIsA428AndChangesNothing(t *testing.T) {
	api := newAPI()
	path, _ := create(t, api)
	replace(t, api, path, "", "Sneaky").wantProblem(428, "precondition-required")
	send(t, api, "GET", path, "").want("Plan", "title")
}

func TestAChangeWithTheCurrentETagSucceedsAndGetsANewETag(t *testing.T) {
	api := newAPI()
	path, etag := create(t, api)
	changed := replace(t, api, path, etag, "Plan v2").wantStatus(200).want("Plan v2", "title")
	if changed.etag() == etag {
		t.Errorf("the ETag is still %s", etag)
	}
	send(t, api, "GET", path, "", "If-None-Match", etag).wantStatus(200).wantHeader("ETag", changed.etag())
}

func TestTheSecondOfTwoEditorsGetsA412InsteadOfALostUpdate(t *testing.T) {
	api := newAPI()
	path, _ := create(t, api)
	readByAlice := send(t, api, "GET", path, "").etag()
	readByBob := send(t, api, "GET", path, "").etag()
	replace(t, api, path, readByAlice, "Alice's edit").wantStatus(200)
	replace(t, api, path, readByBob, "Bob's edit").wantProblem(412, "precondition-failed")
	send(t, api, "GET", path, "").want("Alice's edit", "title")
}

func TestIfMatchComparesStronglyAndAcceptsAListAndAStar(t *testing.T) {
	api := newAPI()
	path, etag := create(t, api)
	replace(t, api, path, "W/"+etag, "Weak").wantProblem(412, "precondition-failed")
	replace(t, api, path, `"other", `+etag, "Listed").wantStatus(200)
	replace(t, api, path, "*", "Any").wantStatus(200)
}

func TestDeleteNeedsTheCurrentETagToo(t *testing.T) {
	api := newAPI()
	path, etag := create(t, api)
	send(t, api, "DELETE", path, "").wantProblem(428, "precondition-required")
	current := replace(t, api, path, etag, "Plan v2").wantStatus(200).etag()
	send(t, api, "DELETE", path, "", "If-Match", etag).wantProblem(412, "precondition-failed")
	send(t, api, "DELETE", path, "", "If-Match", current).wantStatus(204)
	send(t, api, "GET", path, "").wantProblem(404, "document-not-found")
}
