package expr_test

import (
	"errors"
	"fmt"
	"math"
	"math/rand"
	"reflect"
	"strings"
	"testing"

	"dojo/expr"
)

// tokens writes the tokens of a source as "kind text@pos", in one line.
func tokens(source string) (string, error) {
	list, err := expr.Tokenize(source)
	var parts []string
	for _, token := range list {
		parts = append(parts, fmt.Sprintf("%s %s@%d", token.Kind, token.Text, token.Pos))
	}
	return strings.Join(parts, "  "), err
}

func value(source string, env map[string]float64) (float64, error) {
	node, err := expr.Parse(source)
	if err != nil {
		return 0, err
	}
	return expr.Evaluate(node, env)
}

func checkPosition(t *testing.T, source string, err error, pos int) {
	t.Helper()
	var parseError *expr.ParseError
	if !errors.As(err, &parseError) || parseError.Pos != pos {
		t.Errorf("%q: got error %v, want a *ParseError at position %d", source, err, pos)
	}
}

func TestTokenize(t *testing.T) {
	for source, want := range map[string]string{
		"  max(a_1, 3.25)^2 ": "ident max@2  op (@5  ident a_1@6  op ,@9  number 3.25@11  op )@15  op ^@16  number 2@17  eof @19",
		"10 2.5\t\n7":         "number 10@0  number 2.5@3  number 7@8  eof @9",
		"":                    "eof @0",
		"   ":                 "eof @3",
	} {
		if got, err := tokens(source); err != nil || got != want {
			t.Errorf("Tokenize(%q)\ngot  %s (error %v)\nwant %s", source, got, err, want)
		}
	}
}

func TestUnknownCharactersAreRejectedWithTheirPosition(t *testing.T) {
	for source, pos := range map[string]int{
		"3.": 1, "1.2.3": 3, ".5": 0, "1 & 2": 2, "a = 1": 2, "x#": 1, "é": 0, "aé": 1, "٣": 0,
	} {
		_, err := expr.Tokenize(source)
		checkPosition(t, source, err, pos)
	}
}

func TestTrees(t *testing.T) {
	for source, want := range map[string]string{
		"42": "42", "2.5": "2.5", "2.0": "2", "x": "x", "1 + 2 * 3": "(+ 1 (* 2 3))",
		"(1 + 2) * 3": "(* (+ 1 2) 3)", "a - b - c": "(- (- a b) c)", "a / b * c % d": "(% (* (/ a b) c) d)",
		"2 ^ 3 ^ 2": "(^ 2 (^ 3 2))", "a - b - c * 2 ^ 3 ^ 2": "(- (- a b) (* c (^ 2 (^ 3 2))))",
		"-x": "(neg x)", "--x": "(neg (neg x))", "-2 ^ 2": "(neg (^ 2 2))", "2 ^ -1": "(^ 2 (neg 1))",
		"2 * -3": "(* 2 (neg 3))", "1 - -1": "(- 1 (neg 1))", "f()": "(call f)",
		"max(a, b + 1, 3)":      "(call max a (+ b 1) 3)",
		"max(1, min(2, 3)) ^ 2": "(^ (call max 1 (call min 2 3)) 2)", "((((x))))": "x",
	} {
		node, err := expr.Parse(source)
		if err != nil {
			t.Errorf("Parse(%q): %v", source, err)
		} else if got := expr.Sexpr(node); got != want {
			t.Errorf("Parse(%q) = %s, want %s", source, got, want)
		}
	}
}

func TestParseBuildsTheNodes(t *testing.T) {
	got, err := expr.Parse("-f(x) + 2.0")
	want := expr.Binary{
		Op:    "+",
		Left:  expr.Neg{Operand: expr.Call{Name: "f", Args: []expr.Node{expr.Var{Name: "x"}}}},
		Right: expr.Num{Value: 2},
	}
	if err != nil || !reflect.DeepEqual(got, want) {
		t.Errorf("Parse = %#v, %v; want %#v", got, err, want)
	}
}

func TestDeepNesting(t *testing.T) {
	for source, want := range map[string]float64{
		strings.Repeat("(", 100) + "1" + strings.Repeat(")", 100): 1, "1" + strings.Repeat(" + 1", 299): 300,
	} {
		if got, err := value(source, nil); err != nil || got != want {
			t.Errorf("got %v, %v; want %v", got, err, want)
		}
	}
}

func TestSyntaxErrorsPointAtTheOffendingToken(t *testing.T) {
	for source, pos := range map[string]int{
		"": 0, "1 +": 3, "(1 + 2": 6, "1 + 2)": 5, "1 2": 2, "* 3": 0, "f(1,)": 4, "f(1 2)": 4, "x y": 2, "()": 1, "2 ^": 3,
	} {
		node, err := expr.Parse(source)
		checkPosition(t, source, err, pos)
		if err == nil {
			t.Errorf("Parse(%q) = %v", source, node)
		}
	}
}

func TestEvaluate(t *testing.T) {
	env := map[string]float64{"a": 10, "b": 3, "c": 1, "x": 9}
	tenth, fifth := 0.1, 0.2
	for source, want := range map[string]float64{
		"a - b - c * 2 ^ 3 ^ 2": -505, "7 / 2": 3.5, "7 % 3": 1, "-7 % 3": -1, "-2 ^ 2": -4, "2 ^ -1": 0.5,
		"0.1 + 0.2": tenth + fifth, "max(1, x, 3)": 9, "min(4, 2) + abs(-5)": 7, "sqrt(16)": 4,
	} {
		if got, err := value(source, env); err != nil || got != want {
			t.Errorf("%s = %v, %v; want %v", source, got, err, want)
		}
	}
}

func TestEvaluationErrors(t *testing.T) {
	for _, source := range []string{
		"y + 1", "nope(1)", "1 / 0", "5 % (2 - 2)", "0 ^ -1", "sqrt(-1)", "min()", "abs(1, 2)", "max", "1 + -(2 * y)",
	} {
		if got, err := value(source, map[string]float64{"x": 1}); !errors.Is(err, expr.ErrEval) {
			t.Errorf("%s = %v, %v; want an error that wraps ErrEval", source, got, err)
		}
	}
}

// A sample is a random tree, its text with as few parentheses as possible, and its value.
type sample struct {
	node  expr.Node
	text  string
	level int
	value float64
}

const (
	sum = iota + 1
	product
	unary
	power
	atom
)

var sampleEnv = map[string]float64{"x": 3, "y": -7}

func (s sample) in(least int) string {
	if s.level < least {
		return "(" + s.text + ")"
	}
	return s.text
}

func randomSample(random *rand.Rand, depth int) sample {
	kinds := 10
	if depth == 0 {
		kinds = 2
	}
	kind := random.Intn(kinds)
	switch kind {
	case 0:
		n := random.Intn(21)
		return sample{expr.Num{Value: float64(n)}, fmt.Sprint(n), atom, float64(n)}
	case 1:
		name := []string{"x", "y"}[random.Intn(2)]
		return sample{expr.Var{Name: name}, name, atom, sampleEnv[name]}
	}
	a := randomSample(random, depth-1)
	switch kind {
	case 2:
		return sample{expr.Neg{Operand: a.node}, "-" + a.in(unary), unary, -a.value}
	case 3:
		n := random.Intn(4)
		node := expr.Binary{Op: "^", Left: a.node, Right: expr.Num{Value: float64(n)}}
		return sample{node, fmt.Sprintf("%s^%d", a.in(atom), n), power, math.Pow(a.value, float64(n))}
	}
	b := randomSample(random, depth-1)
	switch kind {
	case 4:
		node := expr.Call{Name: "max", Args: []expr.Node{a.node, b.node}}
		return sample{node, "max(" + a.text + ", " + b.text + ")", atom, max(a.value, b.value)}
	case 5, 6:
		return sample{expr.Binary{Op: "+", Left: a.node, Right: b.node}, a.in(sum) + " + " + b.in(product), sum, a.value + b.value}
	case 7, 8:
		return sample{expr.Binary{Op: "-", Left: a.node, Right: b.node}, a.in(sum) + " - " + b.in(product), sum, a.value - b.value}
	}
	return sample{expr.Binary{Op: "*", Left: a.node, Right: b.node}, a.in(product) + "*" + b.in(unary), product, a.value * b.value}
}

func TestRandomTreesSurvivePrintingAndParsing(t *testing.T) {
	random := rand.New(rand.NewSource(2026))
	for range 1500 {
		want := randomSample(random, 5)
		node, err := expr.Parse(want.text)
		if err != nil || !reflect.DeepEqual(node, want.node) {
			t.Fatalf("Parse(%s) = %#v, %v; want %#v", want.text, node, err, want.node)
		}
		got, err := expr.Evaluate(node, sampleEnv)
		if err != nil || got != want.value && !(math.IsNaN(got) && math.IsNaN(want.value)) {
			t.Fatalf("%s = %v, %v; want %v", want.text, got, err, want.value)
		}
	}
}
