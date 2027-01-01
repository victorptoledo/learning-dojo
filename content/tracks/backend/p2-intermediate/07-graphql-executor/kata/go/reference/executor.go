package graphql

import (
	"errors"
	"fmt"
	"maps"
	"slices"
	"strconv"
)

// Executor validates and executes queries against the schema in the README, batching every level.
type Executor struct {
	store    Store
	maxDepth int
}

func NewExecutor(store Store, maxDepth int) *Executor { return &Executor{store, maxDepth} }

// Execute returns the data and the field errors, or only errors when the query is not valid.
func (e *Executor) Execute(query []Field) Result {
	errs := problems("Query", query, nil)
	if depth := depth(query); depth > e.maxDepth {
		errs = append(errs, Error{Message: fmt.Sprintf("Query depth %d exceeds the maximum of %d.", depth, e.maxDepth)})
	}
	if len(errs) > 0 {
		return Result{Errors: errs}
	}
	result := Result{Data: Object{}}
	for _, field := range query {
		value, err := e.root(field)
		if err != nil {
			result.Errors = append(result.Errors, Error{err.Error(), []string{field.ResponseKey()}})
		}
		result.Data = append(result.Data, Entry{field.ResponseKey(), value})
	}
	return result
}

func (e *Executor) root(field Field) (any, error) {
	if field.Name == "books" {
		first := 10
		if given, ok := field.Args["first"].(int); ok {
			first = given
		}
		if first < 1 || first > 50 {
			return nil, errors.New(`Argument "first" must be between 1 and 50.`)
		}
		return e.books(e.store.Books(first), field.Selection), nil
	}
	id, err := strconv.ParseInt(fmt.Sprint(field.Args["id"]), 10, 64)
	if err != nil {
		return nil, nil // not a number: it finds nothing
	}
	var outputs []Object
	if field.Name == "book" {
		found := e.store.BooksByIDs([]int64{id})
		outputs = e.books(slices.Collect(maps.Values(found)), field.Selection)
	} else {
		found := e.store.AuthorsByIDs([]int64{id})
		outputs = e.authors(slices.Collect(maps.Values(found)), field.Selection)
	}
	if len(outputs) == 0 {
		return nil, nil
	}
	return outputs[0], nil
}

// books returns one output per book.
func (e *Executor) books(books []Book, selection []Field) []Object {
	return objects(books, selection, func(field Field) []any {
		switch field.Name {
		case "id":
			return each(books, func(b Book) any { return strconv.FormatInt(b.ID, 10) })
		case "title":
			return each(books, func(b Book) any { return b.Title })
		case "year":
			return each(books, func(b Book) any { return b.Year })
		default:
			return e.authorOfEach(books, field.Selection)
		}
	})
}

// authors returns one output per author.
func (e *Executor) authors(authors []Author, selection []Field) []Object {
	return objects(authors, selection, func(field Field) []any {
		switch field.Name {
		case "id":
			return each(authors, func(a Author) any { return strconv.FormatInt(a.ID, 10) })
		case "name":
			return each(authors, func(a Author) any { return a.Name })
		case "country":
			return each(authors, func(a Author) any { return a.Country })
		default:
			return e.booksOfEach(authors, field.Selection)
		}
	})
}

func (e *Executor) authorOfEach(books []Book, selection []Field) []any {
	ids := map[int64]bool{}
	for _, book := range books {
		ids[book.AuthorID] = true
	}
	if len(ids) == 0 {
		return nil
	}
	found := slices.Collect(maps.Values(e.store.AuthorsByIDs(slices.Collect(maps.Keys(ids)))))
	outputs := map[int64]any{}
	for i, output := range e.authors(found, selection) {
		outputs[found[i].ID] = output
	}
	return each(books, func(b Book) any { return outputs[b.AuthorID] })
}

func (e *Executor) booksOfEach(authors []Author, selection []Field) []any {
	ids := map[int64]bool{}
	for _, author := range authors {
		ids[author.ID] = true
	}
	if len(ids) == 0 {
		return nil
	}
	var found []Book
	for _, books := range e.store.BooksByAuthorIDs(slices.Collect(maps.Keys(ids))) {
		found = append(found, books...)
	}
	outputs := map[int64][]Object{}
	for i, output := range e.books(found, selection) {
		id := found[i].AuthorID
		outputs[id] = append(outputs[id], output)
	}
	// An author without books gets an empty list, not a nil one.
	return each(authors, func(a Author) any { return append([]Object{}, outputs[a.ID]...) })
}

// objects resolves each field for all the parents at once, and puts the values together.
func objects[T any](parents []T, selection []Field, resolve func(Field) []any) []Object {
	outputs := make([]Object, len(parents))
	for _, field := range selection {
		for i, value := range resolve(field) {
			outputs[i] = append(outputs[i], Entry{field.ResponseKey(), value})
		}
	}
	return outputs
}

func each[T any](parents []T, value func(T) any) []any {
	values := make([]any, len(parents))
	for i, parent := range parents {
		values[i] = value(parent)
	}
	return values
}
