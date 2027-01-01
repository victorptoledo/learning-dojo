package tracker

import (
	"fmt"
	"net/http"
	"net/url"
	"strconv"
	"strings"
)

// NewHandler serves the issue tracker.
func NewHandler(tracker *Tracker) http.Handler {
	api := &api{tracker}
	mux := http.NewServeMux()
	mux.Handle("POST /projects", handler(api.createProject))
	mux.Handle("POST /projects/{key}/issues", handler(api.createIssue))
	mux.Handle("GET /projects/{key}/issues", handler(api.search))
	mux.Handle("GET /projects/{key}/issues/{number}", handler(api.get))
	mux.Handle("PATCH /projects/{key}/issues/{number}", handler(api.patch))
	return mux
}

type api struct {
	tracker *Tracker
}

func (a *api) createProject(w http.ResponseWriter, r *http.Request) error {
	request, err := readJSON[Project](r)
	if err != nil {
		return err
	}
	project, err := request.Validated()
	if err != nil {
		return err
	}
	if err := a.tracker.CreateProject(project); err != nil {
		return err
	}
	return writeJSON(w, http.StatusCreated, project)
}

func (a *api) createIssue(w http.ResponseWriter, r *http.Request) error {
	request, err := readJSON[NewIssue](r)
	if err != nil {
		return err
	}
	if request, err = request.Validated(); err != nil {
		return err
	}
	key := r.PathValue("key")
	issue, err := a.tracker.CreateIssue(key, request)
	if err != nil {
		return err
	}
	w.Header().Set("Location", fmt.Sprintf("/projects/%s/issues/%d", key, issue.Number))
	return writeIssue(w, http.StatusCreated, issue)
}

func (a *api) search(w http.ResponseWriter, r *http.Request) error {
	query := r.URL.Query()
	page, err := number(query, "page", 0)
	if err != nil {
		return err
	}
	size, err := number(query, "size", 20)
	if err != nil {
		return err
	}
	if page < 0 || size < 1 || size > 50 {
		return badRequest("page must be 0 or more and size 1 to 50")
	}
	status := Status(query.Get("status"))
	if status != "" && !status.Valid() {
		return badRequest("unknown status %s", status)
	}
	found, err := a.tracker.Search(r.PathValue("key"), Search{status, query.Get("assignee"), page, size})
	if err != nil {
		return err
	}
	return writeJSON(w, http.StatusOK, found)
}

func (a *api) get(w http.ResponseWriter, r *http.Request) error {
	issue, err := a.tracker.Get(r.PathValue("key"), issueNumber(r))
	if err != nil {
		return err
	}
	return writeIssue(w, http.StatusOK, issue)
}

func (a *api) patch(w http.ResponseWriter, r *http.Request) error {
	patch, err := readJSON[map[string]any](r)
	if err != nil {
		return err
	}
	issue, err := a.tracker.Patch(r.PathValue("key"), issueNumber(r), expectedVersion(r), patch)
	if err != nil {
		return err
	}
	return writeIssue(w, http.StatusOK, issue)
}

func writeIssue(w http.ResponseWriter, status int, issue Issue) error {
	w.Header().Set("ETag", strconv.Quote(strconv.Itoa(issue.Version)))
	return writeJSON(w, status, issue)
}

// issueNumber is the number in the path, or 0, which no issue has.
func issueNumber(r *http.Request) int {
	number, err := strconv.Atoi(r.PathValue("number"))
	if err != nil {
		return 0
	}
	return number
}

// expectedVersion is nil without an If-Match, and -1, which never matches, if it is not a version.
func expectedVersion(r *http.Request) *int {
	ifMatch := r.Header.Get("If-Match")
	if ifMatch == "" {
		return nil
	}
	version, err := strconv.Atoi(strings.Trim(ifMatch, `"`))
	if err != nil {
		version = -1
	}
	return &version
}

func number(query url.Values, name string, otherwise int) (int, error) {
	if !query.Has(name) {
		return otherwise, nil
	}
	value, err := strconv.Atoi(query.Get(name))
	if err != nil {
		return 0, badRequest("%s must be a number", name)
	}
	return value, nil
}
