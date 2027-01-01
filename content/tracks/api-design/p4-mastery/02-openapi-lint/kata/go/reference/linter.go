package lint

import (
	"cmp"
	"encoding/json"
	"fmt"
	"maps"
	"regexp"
	"slices"
	"strings"
)

const problemJSON = "application/problem+json"

var (
	verbs = []string{"get", "list", "fetch", "create", "add", "update", "delete", "remove"}

	versionPattern = regexp.MustCompile(`^3\.[12]\.\d+$`)
	kebabCase      = regexp.MustCompile(`^[a-z0-9]+(-[a-z0-9]+)*$`)
	camelCase      = regexp.MustCompile(`^[a-z][a-zA-Z0-9]*$`)
	firstWord      = regexp.MustCompile(`^[a-z]+`)
	template       = regexp.MustCompile(`\{([^}]+)\}`)
	success        = regexp.MustCompile(`^2(\d\d|XX)$`)
	failure        = regexp.MustCompile(`^([45]|default$)`)
)

// Lint checks an OpenAPI document, in JSON, against the company's API style guide (see README.md).
// It returns every finding, sorted by pointer, then rule, then message, or an error when the
// document is not JSON.
func Lint(document []byte) ([]Finding, error) {
	l := linter{operationIDs: map[string]bool{}}
	if err := json.Unmarshal(document, &l.document); err != nil {
		return nil, fmt.Errorf("reading the document: %w", err)
	}
	l.checkRoot()
	for _, path := range slices.Sorted(maps.Keys(l.document.Paths)) {
		l.checkPath(path)
		item := l.document.Paths[path]
		for _, entry := range item.operations() {
			if entry.operation != nil {
				pointer := "/paths/" + escape(path) + "/" + entry.method
				l.checkParameters(path, pointer, slices.Concat(item.Parameters, entry.operation.Parameters))
				l.checkOperation(entry.method, pointer, *entry.operation)
			}
		}
	}
	l.checkSchemas()
	slices.SortFunc(l.findings, func(a, b Finding) int {
		return cmp.Or(
			cmp.Compare(a.Pointer, b.Pointer), cmp.Compare(a.Rule, b.Rule), cmp.Compare(a.Message, b.Message))
	})
	return l.findings, nil
}

type linter struct {
	document     openAPI
	operationIDs map[string]bool
	findings     []Finding
}

func (l *linter) report(rule, pointer, format string, args ...any) {
	l.findings = append(l.findings, Finding{rule, pointer, fmt.Sprintf(format, args...)})
}

func (l *linter) checkRoot() {
	if !versionPattern.MatchString(l.document.OpenAPI) {
		got := cmp.Or(l.document.OpenAPI, "nothing")
		l.report("openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got %s", got)
	}
	if strings.TrimSpace(l.document.Info.Contact.Email) == "" {
		l.report("info-contact", "/info", "info.contact.email is required")
	}
}

func (l *linter) checkPath(path string) {
	pointer := "/paths/" + escape(path)
	if path != "/" && strings.HasSuffix(path, "/") {
		l.report("path-kebab-case", pointer, "path ends with a slash")
	}
	for segment := range strings.SplitSeq(path, "/") {
		if segment == "" || strings.HasPrefix(segment, "{") {
			continue
		}
		if !kebabCase.MatchString(segment) {
			l.report("path-kebab-case", pointer, "segment %s is not lowercase kebab-case", segment)
		}
		if word := firstWord.FindString(segment); slices.Contains(verbs, word) {
			l.report("path-no-verbs", pointer,
				"segment %s starts with the verb %s: let the HTTP method say what happens", segment, word)
		}
	}
}

func (l *linter) checkParameters(path, pointer string, parameters []parameter) {
	for _, match := range template.FindAllStringSubmatch(path, -1) {
		if name := match[1]; !slices.Contains(parameters, parameter{Name: name, In: "path", Required: true}) {
			l.report("path-params-defined", pointer,
				"path parameter %s is not declared as a required path parameter", name)
		}
	}
}

func (l *linter) checkOperation(method, pointer string, operation operation) {
	switch id := operation.OperationID; {
	case id == "":
		l.report("operation-id", pointer, "missing operationId")
	case l.operationIDs[id]:
		l.report("operation-id", pointer, "duplicate operationId %s", id)
	default:
		l.operationIDs[id] = true
	}
	if method == "get" && operation.RequestBody != nil {
		l.report("no-get-body", pointer+"/requestBody", "a GET must not have a request body")
	}
	if operation.Security == nil && len(l.document.Security) == 0 {
		l.report("security-defined", pointer,
			"no security requirement: declare one, or security: [] for a public operation")
	}
	succeeds := false
	for code, response := range operation.Responses {
		succeeds = succeeds || success.MatchString(code)
		_, hasProblem := response.Content[problemJSON]
		if failure.MatchString(code) && len(response.Content) > 0 && !hasProblem {
			l.report("problem-json", pointer+"/responses/"+escape(code), "error responses must use %s", problemJSON)
		}
	}
	if !succeeds {
		l.report("success-response", pointer+"/responses", "no 2xx response")
	}
}

func (l *linter) checkSchemas() {
	for name, schema := range l.document.Components.Schemas {
		for property := range schema.Properties {
			if !camelCase.MatchString(property) {
				l.report("schema-camel-case", "/components/schemas/"+escape(name)+"/properties/"+escape(property),
					"property %s is not camelCase", property)
			}
		}
	}
}

// escape writes a reference token of RFC 6901: "~" becomes "~0" and "/" becomes "~1".
func escape(token string) string {
	return strings.NewReplacer("~", "~0", "/", "~1").Replace(token)
}
