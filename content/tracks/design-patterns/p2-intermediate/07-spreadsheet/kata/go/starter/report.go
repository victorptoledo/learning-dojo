package sheet

// Format is how a table is written: CSV, Markdown, or anything else.
type Format interface {
	Table(header []string, rows [][]string) string
}

// CSV writes comma-separated values.
type CSV struct{}

func (CSV) Table(header []string, rows [][]string) string { return "todo" }

// Markdown writes a pipe table.
type Markdown struct{}

func (Markdown) Table(header []string, rows [][]string) string { return "todo" }

// ValuesReport shows the value of each cell.
type ValuesReport struct{}

// NewValuesReport makes a report of values written through format.
func NewValuesReport(format Format) *ValuesReport { return &ValuesReport{} }

// Render writes the cells of a range as a table.
func (r *ValuesReport) Render(s *Sheet, cells Range) string { return "todo" }

// FormulasReport shows what was typed in each cell.
type FormulasReport struct{}

// NewFormulasReport makes a report of inputs written through format.
func NewFormulasReport(format Format) *FormulasReport { return &FormulasReport{} }

// Render writes the cells of a range as a table.
func (r *FormulasReport) Render(s *Sheet, cells Range) string { return "todo" }
