// Package expr has a lexer, a recursive-descent parser and a tree-walking evaluator for
// arithmetic expressions.
package expr

// Tokenize returns the tokens of the source, ending with an EOF token.
func Tokenize(source string) ([]Token, error) {
	panic("todo write Tokenize()")
}

// Parse returns the tree of a whole expression.
func Parse(source string) (Node, error) {
	panic("todo write Parse()")
}

// Sexpr prints a tree as nested parentheses: (+ 1 (* 2 x)), (neg x), (call max a b).
func Sexpr(node Node) string {
	panic("todo write Sexpr()")
}

// Evaluate returns the value of a tree, with variables from env and the functions of Builtins.
func Evaluate(node Node, env map[string]float64) (float64, error) {
	panic("todo write Evaluate()")
}
