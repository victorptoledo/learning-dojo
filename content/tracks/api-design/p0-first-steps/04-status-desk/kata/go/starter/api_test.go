package desk_test

import (
	"maps"
	"testing"

	"dojo/desk"
)

// want compares a response; no headers and an empty map are the same.
func want(t *testing.T, got, want desk.Response) {
	t.Helper()
	if got.Status != want.Status || got.Body != want.Body || !maps.Equal(got.Headers, want.Headers) {
		t.Errorf("got %+v, want %+v", got, want)
	}
}

func TestReadsAnArticle(t *testing.T) {
	api := desk.NewAPI()
	api.Seed(1, "Status codes")
	got := api.Handle(desk.Request{Method: "GET", Path: "/articles/1", Token: "reader"})
	want(t, got, desk.Response{Status: 200, Headers: map[string]string{"ETag": `"v1"`}, Body: "Status codes"})
}

func TestAsksForCredentials(t *testing.T) {
	got := desk.NewAPI().Handle(desk.Request{Method: "GET", Path: "/articles"})
	want(t, got, desk.Response{Status: 401, Headers: map[string]string{"WWW-Authenticate": "Bearer"}})
}
