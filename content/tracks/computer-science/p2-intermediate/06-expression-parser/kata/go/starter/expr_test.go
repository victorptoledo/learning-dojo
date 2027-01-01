package expr_test

import (
	"slices"
	"testing"

	"dojo/expr"
)

func TestTokensOfASmallExpression(t *testing.T) {
	got, err := expr.Tokenize("x*2")
	want := []expr.Token{{expr.Ident, "x", 0}, {expr.Op, "*", 1}, {expr.Number, "2", 2}, {expr.EOF, "", 3}}
	if err != nil || !slices.Equal(got, want) {
		t.Errorf("Tokenize(x*2) = %v, %v; want %v", got, err, want)
	}
}

func TestPrecedenceShowsInTheTree(t *testing.T) {
	node, err := expr.Parse("1 + 2 * x")
	if err != nil {
		t.Fatal(err)
	}
	if got := expr.Sexpr(node); got != "(+ 1 (* 2 x))" {
		t.Errorf("Sexpr = %s, want (+ 1 (* 2 x))", got)
	}
	if got, err := expr.Evaluate(node, map[string]float64{"x": 10}); err != nil || got != 21 {
		t.Errorf("Evaluate = %v, %v; want 21", got, err)
	}
}
