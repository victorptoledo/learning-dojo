package lint

import (
	"encoding/json"
)

// openAPI has the parts of an OpenAPI document that the rules read. Anything can be missing.
type openAPI struct {
	OpenAPI string `json:"openapi"`
	Info    struct {
		Contact struct {
			Email string `json:"email"`
		} `json:"contact"`
	} `json:"info"`
	Security   []any               `json:"security"`
	Paths      map[string]pathItem `json:"paths"`
	Components struct {
		Schemas map[string]struct {
			Properties map[string]any `json:"properties"`
		} `json:"schemas"`
	} `json:"components"`
}

type pathItem struct {
	Parameters []parameter `json:"parameters"`
	Get        *operation  `json:"get"`
	Put        *operation  `json:"put"`
	Post       *operation  `json:"post"`
	Delete     *operation  `json:"delete"`
	Options    *operation  `json:"options"`
	Head       *operation  `json:"head"`
	Patch      *operation  `json:"patch"`
	Trace      *operation  `json:"trace"`
}

type methodOperation struct {
	method    string
	operation *operation
}

// operations returns every method, in the order of the style guide, with its operation or nil.
func (p pathItem) operations() []methodOperation {
	return []methodOperation{
		{"get", p.Get}, {"put", p.Put}, {"post", p.Post}, {"delete", p.Delete},
		{"options", p.Options}, {"head", p.Head}, {"patch", p.Patch}, {"trace", p.Trace},
	}
}

type parameter struct {
	Name     string `json:"name"`
	In       string `json:"in"`
	Required bool   `json:"required"`
}

type operation struct {
	OperationID string          `json:"operationId"`
	Parameters  []parameter     `json:"parameters"`
	RequestBody json.RawMessage `json:"requestBody"`
	// Security is nil when it is missing, which is not the same as empty.
	Security  []any `json:"security"`
	Responses map[string]struct {
		Content map[string]any `json:"content"`
	} `json:"responses"`
}
