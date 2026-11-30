package library

import "fmt"

// FormatCents turns 1050 into "10.50".
func FormatCents(cents int64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}
