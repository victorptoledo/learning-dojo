package desk_test

import (
	"maps"
	"slices"
	"strings"
	"testing"

	"dojo/desk"
)

const (
	collectionAllow = "GET, HEAD, POST, OPTIONS"
	itemAllow       = "GET, HEAD, PUT, PATCH, DELETE, OPTIONS"
)

func seeded() *desk.API {
	api := desk.NewAPI()
	api.Seed(1, "Status codes")
	api.Seed(2, "Idempotency")
	return api
}

// wantResponse checks a response; headers are pairs: a name and its value.
func wantResponse(t *testing.T, got desk.Response, status int, body string, headers ...string) {
	t.Helper()
	want := map[string]string{}
	for i := 0; i+1 < len(headers); i += 2 {
		want[headers[i]] = headers[i+1]
	}
	if got.Status != status || got.Body != body || !maps.Equal(got.Headers, want) {
		t.Errorf("got %+v, want %d %v %q", got, status, want, body)
	}
}

func read(api *desk.API, path string) desk.Response {
	return api.Handle(desk.Request{Method: "GET", Path: path, Token: "reader"})
}

func write(api *desk.API, method, path, title string) desk.Response {
	return api.Handle(desk.Request{Method: method, Path: path, Token: "writer", Body: title})
}

func writeIf(api *desk.API, etag, method, path, title string) desk.Response {
	return api.Handle(desk.Request{Method: method, Path: path, Token: "writer", Body: title, IfMatch: etag})
}

func TestSafeAndIdempotentMethods(t *testing.T) {
	for _, method := range []string{"GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH", "DELETE"} {
		if got, want := desk.IsSafe(method), slices.Contains([]string{"GET", "HEAD", "OPTIONS"}, method); got != want {
			t.Errorf("IsSafe(%s) = %v", method, got)
		}
		if got, want := desk.IsIdempotent(method), method != "POST" && method != "PATCH"; got != want {
			t.Errorf("IsIdempotent(%s) = %v", method, got)
		}
	}
}

func TestRetriesNeedIdempotencyOrAKey(t *testing.T) {
	for _, c := range []struct {
		method       string
		hasKey, want bool
	}{{"PUT", false, true}, {"DELETE", false, true}, {"POST", false, false}, {"POST", true, true}, {"PATCH", false, false}} {
		if got := desk.MayRetry(c.method, c.hasKey); got != c.want {
			t.Errorf("MayRetry(%s, %v) = %v", c.method, c.hasKey, got)
		}
	}
}

func TestUnknownPathsAre404BeforeAnythingElse(t *testing.T) {
	for _, path := range []string{"/books", "/articles/", "/articles/abc", "/articles/0", "/articles/1/comments"} {
		wantResponse(t, seeded().Handle(desk.Request{Method: "GET", Path: path}), 404, "")
	}
}

func TestMissingOrUnknownTokensAre401WithAChallenge(t *testing.T) {
	for _, request := range []desk.Request{
		{Method: "GET", Path: "/articles/1"}, {Method: "DELETE", Path: "/articles", Token: "admin"},
	} {
		wantResponse(t, seeded().Handle(request), 401, "", "WWW-Authenticate", "Bearer")
	}
}

func TestListsIDsInOrderAndHeadHasNoBody(t *testing.T) {
	api := seeded()
	api.Seed(10, "Caching")
	wantResponse(t, read(api, "/articles"), 200, "1,2,10")
	wantResponse(t, api.Handle(desk.Request{Method: "HEAD", Path: "/articles", Token: "reader"}), 200, "")
}

func TestAnItemHasAnETagAndHeadHasNoBody(t *testing.T) {
	wantResponse(t, read(seeded(), "/articles/2"), 200, "Idempotency", "ETag", `"v1"`)
	head := seeded().Handle(desk.Request{Method: "HEAD", Path: "/articles/2", Token: "reader"})
	wantResponse(t, head, 200, "", "ETag", `"v1"`)
}

func TestAMissingItemIs404(t *testing.T) {
	wantResponse(t, read(seeded(), "/articles/7"), 404, "")
	wantResponse(t, write(seeded(), "PATCH", "/articles/7", "x"), 404, "")
}

func TestOptionsListsTheMethods(t *testing.T) {
	for path, allow := range map[string]string{"/articles": collectionAllow, "/articles/9": itemAllow} {
		options := seeded().Handle(desk.Request{Method: "OPTIONS", Path: path, Token: "reader"})
		wantResponse(t, options, 204, "", "Allow", allow)
	}
}

func TestAMethodTheResourceDoesNotSupportIs405WithAllow(t *testing.T) {
	wantResponse(t, write(seeded(), "DELETE", "/articles", ""), 405, "", "Allow", collectionAllow)
	post := seeded().Handle(desk.Request{Method: "POST", Path: "/articles/1", Token: "reader"})
	wantResponse(t, post, 405, "", "Allow", itemAllow)
}

func TestReadersMayNotWrite(t *testing.T) {
	for _, request := range []desk.Request{
		{Method: "POST", Path: "/articles", Token: "reader", Body: "New"},
		{Method: "DELETE", Path: "/articles/1", Token: "reader"},
		{Method: "DELETE", Path: "/articles/99", Token: "reader"},
	} {
		wantResponse(t, seeded().Handle(request), 403, "")
	}
}

func TestPostCreatesWithALocation(t *testing.T) {
	api := seeded()
	created := write(api, "POST", "/articles", "  Pagination ")
	wantResponse(t, created, 201, "Pagination", "Location", "/articles/3", "ETag", `"v1"`)
	wantResponse(t, read(api, "/articles/3"), 200, "Pagination", "ETag", `"v1"`)
}

func TestPostIsNotIdempotent(t *testing.T) {
	api := seeded()
	write(api, "POST", "/articles", "Pagination")
	wantResponse(t, write(api, "POST", "/articles", "PAGINATION"), 409, "")
	wantResponse(t, read(api, "/articles"), 200, "1,2,3")
}

func TestInvalidTitlesAre422AndCreateNothing(t *testing.T) {
	api := seeded()
	for _, title := range []string{"", "   ", strings.Repeat("x", 81)} {
		wantResponse(t, write(api, "POST", "/articles", title), 422, "")
	}
	longest := strings.Repeat("é", 80)
	wantResponse(t, write(api, "POST", "/articles", longest), 201, longest, "Location", "/articles/3", "ETag", `"v1"`)
	wantResponse(t, read(api, "/articles"), 200, "1,2,3")
}

func TestPutReplacesAndBumpsTheVersion(t *testing.T) {
	api := seeded()
	wantResponse(t, write(api, "PUT", "/articles/1", "Status codes, revised"), 200, "Status codes, revised", "ETag", `"v2"`)
	wantResponse(t, read(api, "/articles/1"), 200, "Status codes, revised", "ETag", `"v2"`)
}

func TestPutOnAMissingItemCreatesIt(t *testing.T) {
	api := seeded()
	created := write(api, "PUT", "/articles/40", "Webhooks")
	wantResponse(t, created, 201, "Webhooks", "Location", "/articles/40", "ETag", `"v1"`)
	created = write(api, "POST", "/articles", "Versioning")
	wantResponse(t, created, 201, "Versioning", "Location", "/articles/41", "ETag", `"v1"`)
}

func TestDeletedIDsAreNotUsedAgain(t *testing.T) {
	api := seeded()
	write(api, "DELETE", "/articles/2", "")
	if got := write(api, "POST", "/articles", "New").Headers["Location"]; got != "/articles/3" {
		t.Errorf("the new article is at %q, want /articles/3", got)
	}
}

func TestAnArticleMayKeepItsOwnTitleButNotTakeAnother(t *testing.T) {
	api := seeded()
	wantResponse(t, write(api, "PATCH", "/articles/2", "idempotency"), 200, "idempotency", "ETag", `"v2"`)
	wantResponse(t, write(api, "PUT", "/articles/2", "Status Codes"), 409, "")
	wantResponse(t, write(api, "PUT", "/articles/2", " "), 422, "")
}

func TestDeleteIs204Then404(t *testing.T) {
	api := seeded()
	wantResponse(t, write(api, "DELETE", "/articles/2", ""), 204, "")
	wantResponse(t, read(api, "/articles/2"), 404, "")
	wantResponse(t, write(api, "DELETE", "/articles/2", ""), 404, "")
}

func TestAStaleIfMatchIs412AndChangesNothing(t *testing.T) {
	api := seeded()
	write(api, "PUT", "/articles/1", "Second version")
	wantResponse(t, writeIf(api, `"v1"`, "PUT", "/articles/1", "Lost update"), 412, "")
	wantResponse(t, read(api, "/articles/1"), 200, "Second version", "ETag", `"v2"`)
	wantResponse(t, writeIf(api, `"v2"`, "PATCH", "/articles/1", "Third version"), 200, "Third version", "ETag", `"v3"`)
}

func TestIfMatchGuardsDeletesAndCreations(t *testing.T) {
	api := seeded()
	wantResponse(t, writeIf(api, `"v9"`, "DELETE", "/articles/1", ""), 412, "")
	wantResponse(t, writeIf(api, `"v1"`, "PUT", "/articles/50", "New"), 412, "")
	wantResponse(t, writeIf(api, `"v1"`, "PATCH", "/articles/50", "New"), 404, "")
	wantResponse(t, writeIf(api, `"v1"`, "DELETE", "/articles/1", ""), 204, "")
}
