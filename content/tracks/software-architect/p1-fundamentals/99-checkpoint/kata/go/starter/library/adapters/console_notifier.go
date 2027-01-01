package adapters

import (
	"fmt"
)

// ConsoleNotifier sends messages to members on the console.
type ConsoleNotifier struct{}

func (ConsoleNotifier) Send(memberID, message string) {
	fmt.Printf("to %s: %s\n", memberID, message)
}
