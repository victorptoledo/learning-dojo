// Package tag writes the name tags of the dojo's dinners.
package tag

import (
	"fmt"
	"strings"
)

// Tag returns the text of a name tag, with the table when there is one.
func Tag(name string, table int) string {
	name = strings.TrimSpace(name)
	if name == "" {
		name = "Guest"
	}
	if table < 1 {
		return name
	}
	return fmt.Sprintf("%s (table %d)", name, table)
}

// Hide keeps the first letter of secret and replaces the others with stars.
func Hide(secret string) string {
	letters := []rune(secret)
	if len(letters) == 0 {
		return ""
	}
	return string(letters[0]) + strings.Repeat("*", len(letters)-1)
}
