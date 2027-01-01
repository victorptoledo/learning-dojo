package graphql

import (
	"bytes"
	"cmp"
	"encoding/json"
	"maps"
)

// Field is one field of a query: alias: name(args) { selection }.
type Field struct {
	Name      string
	Args      map[string]any
	Selection []Field
	Alias     string
}

// F is a field with its selection: F("author", F("name")) is author { name }.
func F(name string, selection ...Field) Field {
	return Field{Name: name, Selection: selection}
}

// With returns the field with one more argument.
func (f Field) With(argument string, value any) Field {
	args := map[string]any{argument: value}
	maps.Copy(args, f.Args)
	f.Args = args
	return f
}

// As returns the field under another key in the response.
func (f Field) As(alias string) Field {
	f.Alias = alias
	return f
}

// ResponseKey is the key of the field in the response: its alias, or its name.
func (f Field) ResponseKey() string { return cmp.Or(f.Alias, f.Name) }

// Error is a message and the response keys that lead to it.
type Error struct {
	Message string
	Path    []string
}

// Result is the answer to a query. Data is nil when the query is invalid.
type Result struct {
	Data   Object
	Errors []Error
}

// Object is a JSON object that keeps its keys in order.
type Object []Entry

type Entry struct {
	Key   string
	Value any
}

// MarshalJSON writes the entries as one JSON object.
func (o Object) MarshalJSON() ([]byte, error) {
	var out bytes.Buffer
	out.WriteByte('{')
	for i, entry := range o {
		if i > 0 {
			out.WriteByte(',')
		}
		key, err := json.Marshal(entry.Key)
		if err != nil {
			return nil, err
		}
		value, err := json.Marshal(entry.Value)
		if err != nil {
			return nil, err
		}
		out.Write(key)
		out.WriteByte(':')
		out.Write(value)
	}
	out.WriteByte('}')
	return out.Bytes(), nil
}
