package articles_test

import (
	"net/http"
	"strings"
	"testing"

	"dojo/articles"
)

// start serves the two original articles.
func start() http.Handler { return articles.NewHandler(articles.NewStore()) }

const update = `{"title": "New", "body": "text"}`

func TestGetAnswersJSONWithAnETagAndCacheControl(t *testing.T) {
	send(t, start(), "GET", "/articles/1", "").wantStatus(200).
		wantHeader("Content-Type", "application/json").
		wantHeader("ETag", `"v1"`).
		wantHeader("Cache-Control", "max-age=60").
		want("Hello, HTTP", "title")
}

func TestAMatchingIfNoneMatchIs304WithoutABody(t *testing.T) {
	handler := start()
	same := send(t, handler, "GET", "/articles/2", "", "If-None-Match", `"v1"`).
		wantStatus(304).wantHeader("ETag", `"v1"`)
	if same.Body.Len() != 0 {
		t.Errorf("a 304 has no body, got %s", same.Body)
	}
	send(t, handler, "GET", "/articles/2", "", "If-None-Match", `"v0"`).wantStatus(200)
}

func TestHeadGivesTheSameHeaders(t *testing.T) {
	// The real server drops the body of a HEAD response; the recorder keeps it.
	send(t, start(), "HEAD", "/articles/1", "").wantStatus(200).
		wantHeader("ETag", `"v1"`).wantHeader("Cache-Control", "max-age=60")
}

func TestUnknownArticlesAre404(t *testing.T) {
	handler := start()
	send(t, handler, "GET", "/articles/99", "").wantStatus(404)
	send(t, handler, "PUT", "/articles/99", update).wantStatus(404)
	send(t, handler, "GET", "/articles/1", "").wantStatus(200)
}

func TestPutCreatesANewVersionWithANewETag(t *testing.T) {
	handler := start()
	send(t, handler, "PUT", "/articles/1", update).
		wantStatus(200).wantHeader("ETag", `"v2"`).want(2, "version")
	send(t, handler, "GET", "/articles/1", "", "If-None-Match", `"v1"`).
		wantStatus(200).want("New", "title")
}

func TestPutWithAStaleIfMatchIs412AndChangesNothing(t *testing.T) {
	handler := start()
	send(t, handler, "PUT", "/articles/2", update, "If-Match", `"v7"`).wantStatus(412)
	send(t, handler, "GET", "/articles/2", "").want("Caching", "title")
	send(t, handler, "PUT", "/articles/2", update, "If-Match", `"v1"`).wantStatus(200)
}

func TestMethodsAndContentTypesThatAreNotSupportedSaySo(t *testing.T) {
	handler := start()
	deleted := send(t, handler, "DELETE", "/articles/1", "").wantStatus(405)
	if allow := deleted.Header().Get("Allow"); !strings.Contains(allow, "GET") {
		t.Errorf("Allow: %q, want it to contain GET", allow)
	}
	send(t, handler, "PUT", "/articles/1", "title=x", "Content-Type", "text/plain").wantStatus(415)
	send(t, handler, "PUT", "/articles/1", update, "Content-Type", "application/json; charset=utf-8").wantStatus(200)
}
