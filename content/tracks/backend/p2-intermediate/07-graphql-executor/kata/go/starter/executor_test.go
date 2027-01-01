package graphql_test

import (
	"testing"

	"dojo/graphql"
)

func TestListsBookTitles(t *testing.T) {
	store := library()
	query := graphql.F("books", graphql.F("title")).With("first", 2)
	result := graphql.NewExecutor(store, 5).Execute([]graphql.Field{query})
	wantData(t, result, `{"books":[{"title":"A Wizard of Earthsea"},{"title":"The Left Hand of Darkness"}]}`)
	wantCalls(t, store, "Books 2")
}
