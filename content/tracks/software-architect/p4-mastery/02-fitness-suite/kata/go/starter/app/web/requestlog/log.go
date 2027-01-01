// Package requestlog remembers what was asked.
package requestlog

var lines []string

func Note(line string) {
	lines = append(lines, line)
}
