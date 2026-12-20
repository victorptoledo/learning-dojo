package sheet

// Cell is one cell: what was typed, its parsed formula and its value. It knows no other cell.
type Cell struct {
	input   string
	formula Expr
	value   float64
}
