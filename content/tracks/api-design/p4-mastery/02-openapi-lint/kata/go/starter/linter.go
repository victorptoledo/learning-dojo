package lint

// Lint checks an OpenAPI document, in JSON, against the company's API style guide (see README.md).
// It returns every finding, sorted by pointer, then rule, then message, or an error when the
// document is not JSON.
func Lint(document []byte) ([]Finding, error) {
	panic("todo")
}
