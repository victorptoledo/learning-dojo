package lint

// Finding is one violation of the style guide.
type Finding struct {
	// Rule is the rule ID, for example "operation-id".
	Rule string
	// Pointer is where it is, as an RFC 6901 JSON Pointer, for example "/paths/~1orders/get".
	Pointer string
	// Message is what is wrong, for a human.
	Message string
}
