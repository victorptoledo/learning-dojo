package adapters

import (
	"fmt"

	"dojo/school/domain"
)

// ConsoleNotifier sends mail as a line on the console.
type ConsoleNotifier struct{}

// Send prints MAIL <name>: <message>.
func (ConsoleNotifier) Send(student domain.Student, message string) {
	fmt.Printf("MAIL %s: %s\n", student.Name, message)
}
