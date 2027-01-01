package graphql_test

import (
	"encoding/json"
	"slices"
	"testing"

	"dojo/graphql"
)

// library is the store the tests query.
func library() *graphql.InMemoryStore {
	return &graphql.InMemoryStore{
		AllBooks: []graphql.Book{
			{ID: 10, Title: "A Wizard of Earthsea", Year: 1968, AuthorID: 1},
			{ID: 11, Title: "The Left Hand of Darkness", Year: 1969, AuthorID: 1},
			{ID: 12, Title: "Solaris", Year: 1961, AuthorID: 2},
			{ID: 13, Title: "The Cyberiad", Year: 1965, AuthorID: 2},
			{ID: 14, Title: "A Lost Book", Year: 1900, AuthorID: 9},
		},
		AllAuthors: []graphql.Author{
			{ID: 1, Name: "Ursula K. Le Guin", Country: new("US")},
			{ID: 2, Name: "Stanisław Lem", Country: new("PL")},
			{ID: 3, Name: "Anonymous"},
		},
	}
}

// wantData compares the data as JSON.
func wantData(t *testing.T, result graphql.Result, want string) {
	t.Helper()
	got, err := json.Marshal(result.Data)
	if err != nil {
		t.Fatal(err)
	}
	if string(got) != want {
		t.Errorf("data:\n got %s\nwant %s", got, want)
	}
}

func wantCalls(t *testing.T, store *graphql.InMemoryStore, want ...string) {
	t.Helper()
	if !slices.Equal(store.Calls, want) {
		t.Errorf("calls:\n got %q\nwant %q", store.Calls, want)
	}
}
