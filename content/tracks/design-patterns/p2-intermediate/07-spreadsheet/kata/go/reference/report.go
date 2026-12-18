package sheet

import "strings"

// Format is the implementation side of the bridge: how a table is written.
type Format interface {
	Table(header []string, rows [][]string) string
}

// CSV writes comma-separated values, quoting cells that need it.
type CSV struct{}

func (CSV) Table(header []string, rows [][]string) string {
	var out strings.Builder
	for _, cells := range append([][]string{header}, rows...) {
		for i, cell := range cells {
			if i > 0 {
				out.WriteByte(',')
			}
			if strings.ContainsAny(cell, ",\"\n") {
				cell = `"` + strings.ReplaceAll(cell, `"`, `""`) + `"`
			}
			out.WriteString(cell)
		}
		out.WriteByte('\n')
	}
	return out.String()
}

// Markdown writes a pipe table, escaping pipes in cells.
type Markdown struct{}

func (Markdown) Table(header []string, rows [][]string) string {
	rule := make([]string, len(header))
	for i := range rule {
		rule[i] = "---"
	}
	var out strings.Builder
	for _, cells := range append([][]string{header, rule}, rows...) {
		out.WriteByte('|')
		for _, cell := range cells {
			out.WriteString(" " + strings.ReplaceAll(cell, "|", `\|`) + " |")
		}
		out.WriteByte('\n')
	}
	return out.String()
}

// Report is the abstraction side of the bridge: what a report shows, written through any Format.
type Report struct {
	format Format
	cell   func(s *Sheet, name string) string
}

// NewValuesReport shows the value of each cell.
func NewValuesReport(format Format) *Report {
	return &Report{format: format, cell: func(s *Sheet, name string) string { return FormatNumber(s.Value(name)) }}
}

// NewFormulasReport shows what was typed in each cell.
func NewFormulasReport(format Format) *Report {
	return &Report{format: format, cell: func(s *Sheet, name string) string { return s.Input(name) }}
}

// Render writes the cells of a range as a table with a "#" column of row numbers.
func (r *Report) Render(s *Sheet, cells Range) string {
	header := []string{"#"}
	var rows [][]string
	current := ""
	for name := range cells.All() {
		if number := name[1:]; number != current {
			current = number
			rows = append(rows, []string{number})
		}
		if len(rows) == 1 {
			header = append(header, name[:1])
		}
		rows[len(rows)-1] = append(rows[len(rows)-1], r.cell(s, name))
	}
	return r.format.Table(header, rows)
}
