package tracker_test

import (
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"sync/atomic"
	"testing"

	"dojo/tracker"
)

const issue = "/projects/DOJO/issues/1"

// start serves a tracker with an empty project DOJO.
func start(t *testing.T) http.Handler {
	t.Helper()
	handler := tracker.NewHandler(tracker.NewTracker())
	addProject(t, handler, "DOJO").wantStatus(201)
	return handler
}

func addProject(t *testing.T, handler http.Handler, key string) answer {
	t.Helper()
	return send(t, handler, "POST", "/projects", fmt.Sprintf(`{"key": %q, "name": "A project"}`, key))
}

func addIssue(t *testing.T, handler http.Handler, project, body string) answer {
	t.Helper()
	return send(t, handler, "POST", "/projects/"+project+"/issues", body)
}

func patch(t *testing.T, handler http.Handler, path, ifMatch, body string) answer {
	t.Helper()
	headers := []string{"Content-Type", "application/merge-patch+json"}
	if ifMatch != "" {
		headers = append(headers, "If-Match", ifMatch)
	}
	return send(t, handler, "PATCH", path, body, headers...)
}

func TestIssuesAreNumberedPerProject(t *testing.T) {
	handler := start(t)
	addProject(t, handler, "BETA")
	first := addIssue(t, handler, "DOJO", `{"title": "first"}`).wantStatus(201).want("DOJO-1", "key")
	if location := first.Header().Get("Location"); !strings.HasSuffix(location, issue) {
		t.Errorf("Location: %q, want ...%s", location, issue)
	}
	addIssue(t, handler, "DOJO", `{"title": "second"}`).want(2, "number")
	addIssue(t, handler, "BETA", `{"title": "other"}`).want("BETA-1", "key")
}

func TestProjectsAndIssuesAreValidated(t *testing.T) {
	handler := start(t)
	addProject(t, handler, "lower").wantStatus(400)
	send(t, handler, "POST", "/projects", `{"key": "OK", "name": " "}`).wantStatus(400)
	addProject(t, handler, "DOJO").wantStatus(409)
	addIssue(t, handler, "DOJO", `{"title": " "}`).wantStatus(400)
	addIssue(t, handler, "DOJO", fmt.Sprintf(`{"title": %q}`, strings.Repeat("x", 201))).wantStatus(400)
	addIssue(t, handler, "NOPE", `{"title": "t"}`).wantStatus(404)
}

func TestAnIssueHasItsVersionAsETag(t *testing.T) {
	handler := start(t)
	addIssue(t, handler, "DOJO", `{"title": "etag"}`).wantHeader("ETag", `"0"`)
	send(t, handler, "GET", issue, "").wantStatus(200).wantHeader("ETag", `"0"`).want("OPEN", "status")
	send(t, handler, "GET", "/projects/DOJO/issues/9", "").wantStatus(404).want("issue DOJO-9 not found", "detail")
	send(t, handler, "GET", "/projects/DOJO/issues/0", "").wantStatus(404)
}

func TestPatchNeedsIfMatchAndRefusesStaleVersions(t *testing.T) {
	handler := start(t)
	addIssue(t, handler, "DOJO", `{"title": "lock me"}`)
	patch(t, handler, issue, "", `{"status": "DONE"}`).wantStatus(428)
	patch(t, handler, issue, `"0"`, `{"status": "IN_PROGRESS"}`).
		wantStatus(200).wantHeader("ETag", `"1"`).want("IN_PROGRESS", "status")
	patch(t, handler, issue, `"0"`, `{"status": "DONE"}`).
		wantStatus(412).want("the issue changed; its version is now 1", "detail")
	patch(t, handler, issue, `"one"`, `{"status": "DONE"}`).wantStatus(412)
	send(t, handler, "GET", issue, "").want("IN_PROGRESS", "status")
}

func TestAMergePatchSetsPresentFieldsAndNullClears(t *testing.T) {
	handler := start(t)
	addIssue(t, handler, "DOJO", `{"title": "patch me", "assignee": "ada"}`)
	patch(t, handler, issue, `"0"`, `{"title": "patched"}`).
		want("patched", "title").want("ada", "assignee").want("OPEN", "status")
	patch(t, handler, issue, `"1"`, `{"assignee": null}`).
		wantStatus(200).want(nil, "assignee").want("patched", "title")
}

func TestBadPatchesAre400AndChangeNothing(t *testing.T) {
	handler := start(t)
	addIssue(t, handler, "DOJO", `{"title": "strict"}`)
	for _, body := range []string{
		`{"status": "LATER"}`, `{"number": 7}`, `{"title": ""}`, `{"title": null}`,
		`{"title": "kept out", "version": 3}`, `["title"]`,
	} {
		t.Run(body, func(t *testing.T) { patch(t, handler, issue, `"0"`, body).wantStatus(400) })
	}
	send(t, handler, "GET", issue, "").wantHeader("ETag", `"0"`).want("strict", "title")
}

func TestListsAreFilteredPaginatedAndSortedByNumber(t *testing.T) {
	handler := start(t)
	for _, assignee := range []string{"ada", "linus", "ada", "ada"} {
		addIssue(t, handler, "DOJO", fmt.Sprintf(`{"title": "t", "assignee": %q}`, assignee))
	}
	patch(t, handler, "/projects/DOJO/issues/4", `"0"`, `{"status": "DONE"}`)
	send(t, handler, "GET", "/projects/DOJO/issues?assignee=ada&status=OPEN", "").want(2, "total").
		want("DOJO-1", "items", 0, "key").want("DOJO-3", "items", 1, "key").want(nil, "items", 2)
	send(t, handler, "GET", "/projects/DOJO/issues?page=1&size=3", "").
		want(4, "items", 0, "number").want(nil, "items", 1).
		want(1, "page").want(3, "size").want(4, "total")
	send(t, handler, "GET", "/projects/DOJO/issues?page=9", "").want([]any{}, "items").want(4, "total")
}

func TestOutOfRangePagesAndUnknownFiltersAre400(t *testing.T) {
	handler := start(t)
	for _, query := range []string{"size=51", "size=0", "page=-1", "page=x", "status=SOMEDAY"} {
		t.Run(query, func(t *testing.T) { send(t, handler, "GET", "/projects/DOJO/issues?"+query, "").wantStatus(400) })
	}
	send(t, handler, "GET", "/projects/NOPE/issues", "").wantStatus(404)
}

func TestConcurrentRequestsGetDifferentNumbersAndOnePatchWins(t *testing.T) {
	handler := start(t)
	var group sync.WaitGroup
	for range 200 {
		group.Go(func() {
			request := httptest.NewRequest("POST", "/projects/DOJO/issues", strings.NewReader(`{"title": "t"}`))
			handler.ServeHTTP(httptest.NewRecorder(), request)
		})
	}
	group.Wait()
	send(t, handler, "GET", "/projects/DOJO/issues", "").want(200, "total")
	send(t, handler, "GET", "/projects/DOJO/issues/200", "").wantStatus(200)

	var changed, refused atomic.Int32
	for range 8 {
		group.Go(func() {
			request := httptest.NewRequest("PATCH", issue, strings.NewReader(`{"title": "edit"}`))
			request.Header.Set("If-Match", `"0"`)
			recorder := httptest.NewRecorder()
			handler.ServeHTTP(recorder, request)
			switch recorder.Code {
			case http.StatusOK:
				changed.Add(1)
			case http.StatusPreconditionFailed:
				refused.Add(1)
			}
		})
	}
	group.Wait()
	if changed.Load() != 1 || refused.Load() != 7 {
		t.Errorf("%d patches won and %d were refused, want 1 and 7", changed.Load(), refused.Load())
	}
}
