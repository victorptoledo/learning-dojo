package sheet

import "errors"

// Expr is a parsed formula. todo: one type per kind of expression (number, reference, operation, SUM).
type Expr interface {
	Eval(cells func(name string) float64) float64
	// Refs are the cells the expression reads, each once, in any order.
	Refs() []string
}

// Parse turns formula text (without the leading '=') into an expression tree.
// todo: numbers, cell references, + - * /, parentheses and SUM(A1:B2).
func Parse(text string) (Expr, error) {
	return nil, errors.New("todo")
}
