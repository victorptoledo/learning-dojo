package graphql_test

import (
	"slices"
	"strings"
	"testing"

	"dojo/graphql"
)

var f = graphql.F

// run executes a query on a new library.
func run(maxDepth int, query ...graphql.Field) (graphql.Result, *graphql.InMemoryStore) {
	store := library()
	return graphql.NewExecutor(store, maxDepth).Execute(query), store
}

// wantErrors compares the errors, each written as "path: message".
func wantErrors(t *testing.T, result graphql.Result, want ...string) {
	t.Helper()
	var got []string
	for _, err := range result.Errors {
		got = append(got, strings.Join(err.Path, ".")+": "+err.Message)
	}
	if !slices.Equal(got, want) {
		t.Errorf("errors:\n got %q\nwant %q", got, want)
	}
}

// wantInvalid checks that there are only errors, and that the store was not called.
func wantInvalid(t *testing.T, result graphql.Result, store *graphql.InMemoryStore, want ...string) {
	t.Helper()
	if result.Data != nil {
		t.Errorf("data %v, want nil", result.Data)
	}
	wantErrors(t, result, want...)
	wantCalls(t, store)
}

func TestBooksDefaultToTheFirstTen(t *testing.T) {
	result, store := run(10, f("books", f("year")))
	wantData(t, result, `{"books":[{"year":1968},{"year":1969},{"year":1961},{"year":1965},{"year":1900}]}`)
	wantCalls(t, store, "Books 10")
}

func TestIDsAreStringsAndKeysFollowTheSelection(t *testing.T) {
	result, _ := run(10, f("books", f("year"), f("id"), f("title")).With("first", 1))
	wantData(t, result, `{"books":[{"year":1968,"id":"10","title":"A Wizard of Earthsea"}]}`)
}

func TestAliasesRenameTheKeys(t *testing.T) {
	result, _ := run(10, f("books", f("title").As("name")).With("first", 1).As("top"))
	wantData(t, result, `{"top":[{"name":"A Wizard of Earthsea"}]}`)
}

func TestRootFieldsRunInOrder(t *testing.T) {
	result, store := run(10, f("author", f("name")).With("id", "2"), f("books", f("id")).With("first", 1))
	wantData(t, result, `{"author":{"name":"Stanisław Lem"},"books":[{"id":"10"}]}`)
	wantCalls(t, store, "AuthorsByIDs [2]", "Books 1")
}

func TestTheAuthorsOfAListLoadInOneCallAndAMissingOneIsNil(t *testing.T) {
	result, store := run(10, f("books", f("id"), f("author", f("name"))))
	wantData(t, result, `{"books":[{"id":"10","author":{"name":"Ursula K. Le Guin"}},`+
		`{"id":"11","author":{"name":"Ursula K. Le Guin"}},{"id":"12","author":{"name":"Stanisław Lem"}},`+
		`{"id":"13","author":{"name":"Stanisław Lem"}},{"id":"14","author":null}]}`)
	wantErrors(t, result)
	wantCalls(t, store, "Books 10", "AuthorsByIDs [1 2 9]")
}

func TestEveryLevelIsOneCall(t *testing.T) {
	author := f("author", f("books", f("title"), f("author", f("country"))))
	result, store := run(10, f("books", author).With("first", 3))
	leGuin := `{"author":{"books":[{"title":"A Wizard of Earthsea","author":{"country":"US"}},` +
		`{"title":"The Left Hand of Darkness","author":{"country":"US"}}]}}`
	lem := `{"author":{"books":[{"title":"Solaris","author":{"country":"PL"}},` +
		`{"title":"The Cyberiad","author":{"country":"PL"}}]}}`
	wantData(t, result, `{"books":[`+leGuin+`,`+leGuin+`,`+lem+`]}`)
	wantCalls(t, store, "Books 3", "AuthorsByIDs [1 2]", "BooksByAuthorIDs [1 2]", "AuthorsByIDs [1 2]")
}

func TestAnEmptyLevelMakesNoCall(t *testing.T) {
	empty := &graphql.InMemoryStore{}
	result := graphql.NewExecutor(empty, 5).Execute([]graphql.Field{f("books", f("author", f("name")))})
	wantData(t, result, `{"books":[]}`)
	wantCalls(t, empty, "Books 10")
}

func TestABookByIDWithItsAuthor(t *testing.T) {
	result, store := run(10, f("book", f("title"), f("author", f("name"), f("country"))).With("id", "12"))
	wantData(t, result, `{"book":{"title":"Solaris","author":{"name":"Stanisław Lem","country":"PL"}}}`)
	wantCalls(t, store, "BooksByIDs [12]", "AuthorsByIDs [2]")
}

func TestAnUnknownIDIsNil(t *testing.T) {
	result, _ := run(10, f("book", f("title")).With("id", "99"))
	wantData(t, result, `{"book":null}`)
	wantErrors(t, result)
}

func TestAnIDThatIsNotANumberFindsNothingWithoutACall(t *testing.T) {
	result, store := run(10, f("author", f("name")).With("id", "lem"))
	wantData(t, result, `{"author":null}`)
	wantErrors(t, result)
	wantCalls(t, store)
}

func TestAnAuthorWithNoBooksAndNoCountry(t *testing.T) {
	result, _ := run(10, f("author", f("name"), f("country"), f("books", f("title"))).With("id", "3"))
	wantData(t, result, `{"author":{"name":"Anonymous","country":null,"books":[]}}`)
}

func TestFirstOutOfRangeIsAFieldError(t *testing.T) {
	for _, first := range []int{0, 51} {
		result, store := run(10,
			f("books", f("title")).With("first", first).As("page"), f("book", f("title")).With("id", "10"))
		wantData(t, result, `{"page":null,"book":{"title":"A Wizard of Earthsea"}}`)
		wantErrors(t, result, `page: Argument "first" must be between 1 and 50.`)
		wantCalls(t, store, "BooksByIDs [10]")
	}
}

func TestFirstAtTheLimitsIsFine(t *testing.T) {
	for _, first := range []int{1, 50} {
		result, _ := run(10, f("books", f("id")).With("first", first))
		wantErrors(t, result)
	}
}

func TestAnUnknownFieldRejectsTheWholeQuery(t *testing.T) {
	result, store := run(10, f("books", f("title")), f("books", f("author", f("age"))).As("more"))
	wantInvalid(t, result, store, `more.author.age: Cannot query field "age" on type "Author".`)
}

func TestAnUnknownRootField(t *testing.T) {
	result, store := run(10, f("publishers", f("name")))
	wantInvalid(t, result, store, `publishers: Cannot query field "publishers" on type "Query".`)
}

func TestObjectsNeedASelectionAndScalarsMustNotHaveOne(t *testing.T) {
	result, store := run(10, f("books", f("author"), f("title", f("length"))))
	wantInvalid(t, result, store,
		`books.author: Field "author" of type "Author" must have a selection of subfields.`,
		`books.title: Field "title" must not have a selection since type "String" has no subfields.`)
}

func TestArgumentsAreChecked(t *testing.T) {
	result, store := run(10, f("book", f("title")), f("books", f("title")).With("limit", 5))
	wantInvalid(t, result, store,
		`book: Field "book" argument "id" is required.`, `books: Unknown argument "limit" on field "Query.books".`)
}

func TestAQueryDeeperThanTheLimitIsRejected(t *testing.T) {
	query := f("books", f("author", f("books", f("title"))))
	result, store := run(3, query)
	wantInvalid(t, result, store, ": Query depth 4 exceeds the maximum of 3.")
	result, _ = run(4, query)
	wantErrors(t, result)
}

func TestEveryProblemIsReportedWithTheDepthLast(t *testing.T) {
	result, store := run(2, f("books", f("author", f("books", f("pages")))), f("book", f("id")))
	wantInvalid(t, result, store,
		`books.author.books.pages: Cannot query field "pages" on type "Book".`,
		`book: Field "book" argument "id" is required.`,
		": Query depth 4 exceeds the maximum of 2.")
}
