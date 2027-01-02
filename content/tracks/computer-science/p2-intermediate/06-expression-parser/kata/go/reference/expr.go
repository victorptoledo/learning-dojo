// Package expr has a lexer, a recursive-descent parser and a tree-walking evaluator for
// arithmetic expressions.
package expr

import (
	"fmt"
	"math"
	"regexp"
	"strconv"
	"strings"
)

// Tokenize returns the tokens of the source, ending with an EOF token.
func Tokenize(source string) ([]Token, error) {
	var tokens []Token
	for pos := 0; pos < len(source); {
		match := tokenPattern.FindStringSubmatch(source[pos:])
		if match == nil {
			r := []rune(source[pos:])[0]
			return nil, &ParseError{fmt.Sprintf("unexpected character %q", r), pos}
		}
		for i, kind := range []Kind{Number, Ident, Op} {
			if text := match[i+1]; text != "" {
				tokens = append(tokens, Token{kind, text, pos})
			}
		}
		pos += len(match[0])
	}
	return append(tokens, Token{EOF, "", len(source)}), nil
}

// Parse returns the tree of a whole expression.
func Parse(source string) (Node, error) {
	tokens, err := Tokenize(source)
	if err != nil {
		return nil, err
	}
	p := &parser{tokens: tokens}
	node, err := p.expr()
	if err != nil {
		return nil, err
	}
	if p.peek().Kind != EOF {
		return nil, p.unexpected("the end of the expression")
	}
	return node, nil
}

// Sexpr prints a tree as nested parentheses: (+ 1 (* 2 x)), (neg x), (call max a b).
func Sexpr(node Node) string {
	switch n := node.(type) {
	case Num:
		return strconv.FormatFloat(n.Value, 'f', -1, 64)
	case Var:
		return n.Name
	case Neg:
		return "(neg " + Sexpr(n.Operand) + ")"
	case Binary:
		return "(" + n.Op + " " + Sexpr(n.Left) + " " + Sexpr(n.Right) + ")"
	case Call:
		parts := []string{"call", n.Name}
		for _, arg := range n.Args {
			parts = append(parts, Sexpr(arg))
		}
		return "(" + strings.Join(parts, " ") + ")"
	}
	panic(fmt.Sprintf("not a node: %T", node))
}

// Evaluate returns the value of a tree, with variables from env and the functions of Builtins.
func Evaluate(node Node, env map[string]float64) (float64, error) {
	switch n := node.(type) {
	case Num:
		return n.Value, nil
	case Var:
		value, known := env[n.Name]
		if !known {
			return 0, fmt.Errorf("%w: unknown variable %s", ErrEval, n.Name)
		}
		return value, nil
	case Neg:
		value, err := Evaluate(n.Operand, env)
		return -value, err
	case Binary:
		values, err := evaluateAll([]Node{n.Left, n.Right}, env)
		if err != nil {
			return 0, err
		}
		return operate(n.Op, values[0], values[1])
	case Call:
		args, err := evaluateAll(n.Args, env)
		if err != nil {
			return 0, err
		}
		return call(n.Name, args)
	}
	return 0, fmt.Errorf("%w: %T is not a node", ErrEval, node)
}

var tokenPattern = regexp.MustCompile(`^(?:\s+|([0-9]+(?:\.[0-9]+)?)|([A-Za-z_][A-Za-z0-9_]*)|([-+*/%^(),]))`)

func evaluateAll(nodes []Node, env map[string]float64) ([]float64, error) {
	values := make([]float64, len(nodes))
	for i, node := range nodes {
		value, err := Evaluate(node, env)
		if err != nil {
			return nil, err
		}
		values[i] = value
	}
	return values, nil
}

func operate(op string, a, b float64) (float64, error) {
	if b == 0 && (op == "/" || op == "%") || op == "^" && a == 0 && b < 0 {
		return 0, fmt.Errorf("%w: division by zero", ErrEval)
	}
	switch op {
	case "+":
		return a + b, nil
	case "-":
		return a - b, nil
	case "*":
		return a * b, nil
	case "/":
		return a / b, nil
	case "%":
		return math.Mod(a, b), nil
	case "^":
		return math.Pow(a, b), nil
	}
	return 0, fmt.Errorf("%w: unknown operator %s", ErrEval, op)
}

func call(name string, args []float64) (float64, error) {
	builtin, known := Builtins[name]
	switch {
	case !known:
		return 0, fmt.Errorf("%w: unknown function %s", ErrEval, name)
	case len(args) < builtin.MinArgs || len(args) > builtin.MaxArgs:
		return 0, fmt.Errorf("%w: wrong number of arguments for %s", ErrEval, name)
	case name == "sqrt" && args[0] < 0:
		return 0, fmt.Errorf("%w: the square root of a negative number", ErrEval)
	}
	return builtin.Apply(args...), nil
}

type parser struct {
	tokens []Token
	next   int
}

func (p *parser) peek() Token { return p.tokens[p.next] }

func (p *parser) advance() Token {
	p.next++
	return p.tokens[p.next-1]
}

// at reports whether the next token is one of these one-character operators.
func (p *parser) at(operators string) bool {
	return p.peek().Kind == Op && strings.Contains(operators, p.peek().Text)
}

func (p *parser) expect(text string) error {
	if !p.at(text) {
		return p.unexpected("'" + text + "'")
	}
	p.advance()
	return nil
}

func (p *parser) unexpected(wanted string) error {
	found := "'" + p.peek().Text + "'"
	if p.peek().Kind == EOF {
		found = "the end"
	}
	return &ParseError{"expected " + wanted + " but found " + found, p.peek().Pos}
}

// leftAssociative parses operand (operator operand)*.
func (p *parser) leftAssociative(operators string, operand func() (Node, error)) (Node, error) {
	node, err := operand()
	for err == nil && p.at(operators) {
		op := p.advance().Text
		var right Node
		right, err = operand()
		node = Binary{op, node, right}
	}
	return node, err
}

func (p *parser) expr() (Node, error) { return p.leftAssociative("+-", p.term) }
func (p *parser) term() (Node, error) { return p.leftAssociative("*/%", p.unary) }

func (p *parser) unary() (Node, error) {
	if !p.at("-") {
		return p.power()
	}
	p.advance()
	operand, err := p.unary()
	return Neg{operand}, err
}

func (p *parser) power() (Node, error) {
	left, err := p.atom()
	if err != nil || !p.at("^") {
		return left, err
	}
	p.advance()
	right, err := p.unary()
	return Binary{"^", left, right}, err
}

func (p *parser) atom() (Node, error) {
	switch {
	case p.at("("):
		p.advance()
		node, err := p.expr()
		if err != nil {
			return nil, err
		}
		return node, p.expect(")")
	case p.peek().Kind == Number:
		value, err := strconv.ParseFloat(p.advance().Text, 64)
		return Num{value}, err
	case p.peek().Kind == Ident:
		name := p.advance().Text
		if !p.at("(") {
			return Var{name}, nil
		}
		args, err := p.arguments()
		return Call{name, args}, err
	}
	return nil, p.unexpected("a number, a name or '('")
}

func (p *parser) arguments() ([]Node, error) {
	var args []Node
	p.advance() // the opening parenthesis
	for !p.at(")") || len(args) > 0 {
		arg, err := p.expr()
		if err != nil {
			return nil, err
		}
		args = append(args, arg)
		if !p.at(",") {
			break
		}
		p.advance()
	}
	return args, p.expect(")")
}
