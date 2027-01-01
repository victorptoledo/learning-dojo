package graphql

import (
	"fmt"
	"maps"
	"slices"
)

var scalars = map[string]bool{"ID": true, "String": true, "Int": true}

var fields = map[string]map[string]string{
	"Query":  {"books": "Book", "book": "Book", "author": "Author"},
	"Book":   {"id": "ID", "title": "String", "year": "Int", "author": "Author"},
	"Author": {"id": "ID", "name": "String", "country": "String", "books": "Book"},
}

// argument is the one a field takes; the zero value is none.
type argument struct {
	name     string
	required bool
}

var arguments = map[string]argument{
	"Query.books":  {"first", false},
	"Query.book":   {"id", true},
	"Query.author": {"id", true},
}

func problems(typeName string, selection []Field, parent []string) []Error {
	var found []Error
	for _, field := range selection {
		path := append(slices.Clone(parent), field.ResponseKey())
		report := func(format string, args ...any) {
			found = append(found, Error{fmt.Sprintf(format, args...), path})
		}
		fieldType, ok := fields[typeName][field.Name]
		if !ok {
			report("Cannot query field %q on type %q.", field.Name, typeName)
			continue
		}
		allowed := arguments[typeName+"."+field.Name]
		for _, name := range slices.Sorted(maps.Keys(field.Args)) {
			if name != allowed.name {
				report("Unknown argument %q on field %q.", name, typeName+"."+field.Name)
			}
		}
		if _, given := field.Args[allowed.name]; allowed.required && !given {
			report("Field %q argument %q is required.", field.Name, allowed.name)
		}
		switch selected := len(field.Selection) > 0; {
		case scalars[fieldType] && selected:
			report("Field %q must not have a selection since type %q has no subfields.", field.Name, fieldType)
		case !scalars[fieldType] && !selected:
			report("Field %q of type %q must have a selection of subfields.", field.Name, fieldType)
		default:
			found = append(found, problems(fieldType, field.Selection, path)...)
		}
	}
	return found
}

func depth(selection []Field) int {
	deepest := 0
	for _, field := range selection {
		deepest = max(deepest, 1+depth(field.Selection))
	}
	return deepest
}
