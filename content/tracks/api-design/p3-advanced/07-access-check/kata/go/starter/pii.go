package access

// PiiKind is a kind of personal data.
type PiiKind int

const (
	Email PiiKind = iota + 1
	Phone
	Name
	Secret
)

// Redact returns a new record with personal data masked, unless the scopes have pii:read.
func Redact(record map[string]any, classification map[string]PiiKind, scopes []string) map[string]any {
	panic("todo ")
}
