package desk

import (
	"fmt"
	"maps"
	"net/http"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"unicode/utf8"
)

var (
	itemPath          = regexp.MustCompile(`^/articles/([1-9][0-9]{0,17})$`)
	collectionMethods = []string{http.MethodGet, http.MethodHead, http.MethodPost, http.MethodOptions}
	itemMethods       = []string{
		http.MethodGet, http.MethodHead, http.MethodPut, http.MethodPatch, http.MethodDelete, http.MethodOptions,
	}
)

type article struct {
	title   string
	version int
}

func (a article) etag() string {
	return fmt.Sprintf(`"v%d"`, a.version)
}

// API is an in-memory articles API that answers with the right status codes; see the README.
type API struct {
	articles map[int64]article
	nextID   int64
}

func NewAPI() *API {
	return &API{articles: map[int64]article{}, nextID: 1}
}

// Seed stores an article directly, as version 1, for tests and seed data.
func (a *API) Seed(id int64, title string) {
	a.store(id, article{title, 1})
}

func (a *API) Handle(request Request) Response {
	item := itemPath.FindStringSubmatch(request.Path)
	if item == nil && request.Path != "/articles" {
		return Response{Status: http.StatusNotFound}
	}
	if request.Token != "reader" && request.Token != "writer" {
		return Response{Status: http.StatusUnauthorized, Headers: map[string]string{"WWW-Authenticate": "Bearer"}}
	}
	methods := collectionMethods
	if item != nil {
		methods = itemMethods
	}
	allow := map[string]string{"Allow": strings.Join(methods, ", ")}
	if !slices.Contains(methods, request.Method) {
		return Response{Status: http.StatusMethodNotAllowed, Headers: allow}
	}
	if request.Method == http.MethodOptions {
		return Response{Status: http.StatusNoContent, Headers: allow}
	}
	if !IsSafe(request.Method) && request.Token != "writer" {
		return Response{Status: http.StatusForbidden}
	}
	if item != nil {
		id, err := strconv.ParseInt(item[1], 10, 64)
		if err != nil {
			return Response{Status: http.StatusNotFound}
		}
		return a.item(request, id)
	}
	switch request.Method {
	case http.MethodPost:
		return a.write(a.nextID, request.Body)
	case http.MethodHead:
		return Response{Status: http.StatusOK}
	}
	var ids []string
	for _, id := range slices.Sorted(maps.Keys(a.articles)) {
		ids = append(ids, strconv.FormatInt(id, 10))
	}
	return Response{Status: http.StatusOK, Body: strings.Join(ids, ",")}
}

func (a *API) item(request Request, id int64) Response {
	current, found := a.articles[id]
	if !found && request.Method != http.MethodPut {
		return Response{Status: http.StatusNotFound}
	}
	if request.IfMatch != "" && (!found || request.IfMatch != current.etag()) {
		return Response{Status: http.StatusPreconditionFailed}
	}
	switch request.Method {
	case http.MethodPut, http.MethodPatch:
		return a.write(id, request.Body)
	case http.MethodDelete:
		delete(a.articles, id)
		return Response{Status: http.StatusNoContent}
	}
	response := Response{Status: http.StatusOK, Headers: map[string]string{"ETag": current.etag()}}
	if request.Method == http.MethodGet {
		response.Body = current.title
	}
	return response
}

// write creates or replaces an article: 201 or 200.
func (a *API) write(id int64, body string) Response {
	title := strings.TrimSpace(body)
	if title == "" || utf8.RuneCountInString(title) > 80 {
		return Response{Status: http.StatusUnprocessableEntity}
	}
	for other, current := range a.articles {
		if other != id && strings.EqualFold(current.title, title) {
			return Response{Status: http.StatusConflict}
		}
	}
	old, found := a.articles[id]
	updated := article{title, old.version + 1}
	a.store(id, updated)
	response := Response{Status: http.StatusOK, Headers: map[string]string{"ETag": updated.etag()}, Body: title}
	if !found {
		response.Status = http.StatusCreated
		response.Headers["Location"] = fmt.Sprintf("/articles/%d", id)
	}
	return response
}

func (a *API) store(id int64, updated article) {
	a.articles[id] = updated
	a.nextID = max(a.nextID, id+1)
}
