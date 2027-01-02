// Package script compiles a small imperative language to stack-machine bytecode, and runs it.
package script

import (
	"fmt"
	"regexp"
	"strconv"
)

// Compile returns the bytecode of a program.
func Compile(source string) (code []Instr, err error) {
	// The parser reports an error with a panic, so that its methods do not have to check for it.
	defer func() {
		if r := recover(); r != nil {
			compileError, ok := r.(*CompileError)
			if !ok {
				panic(r)
			}
			code, err = nil, compileError
		}
	}()
	p := &parser{tokens: tokenize(source), slots: map[string]int{}}
	p.statements(p.atEnd)
	return p.code, nil
}

type kind int

const (
	number kind = iota
	name
	symbol // or a keyword
	newline
	end
)

type token struct {
	kind kind
	text string
	line int
}

var (
	tokenPattern = regexp.MustCompile(
		`^(?:[ \t\r]+|#[^\n]*|([0-9]+)|([A-Za-z_][A-Za-z0-9_]*)|([<>=!]=|[-+*/%<>=(){};])|(\n))`)
	keywords    = map[string]bool{"let": true, "print": true, "while": true, "if": true, "else": true}
	sums        = map[string]Op{"+": Add, "-": Sub}
	products    = map[string]Op{"*": Mul, "/": Div, "%": Mod}
	comparisons = map[string]Op{"<": Lt, "<=": Le, ">": Gt, ">=": Ge, "==": Eq, "!=": Ne}
)

func tokenize(source string) []token {
	var tokens []token
	line := 1
	for source != "" {
		match := tokenPattern.FindStringSubmatch(source)
		if match == nil {
			panic(&CompileError{fmt.Sprintf("unexpected character %q", []rune(source)[0]), line})
		}
		for i, text := range match[1:] {
			if text == "" {
				continue
			}
			t := token{kind(i), text, line}
			if t.kind == number {
				if _, err := strconv.ParseInt(text, 10, 64); err != nil {
					panic(&CompileError{"number too large: " + text, line})
				}
			}
			if keywords[text] {
				t.kind = symbol
			}
			if t.kind == newline {
				line++
			}
			tokens = append(tokens, t)
		}
		source = source[len(match[0]):]
	}
	return append(tokens, token{end, "", line})
}

// A parser emits code while it recognises each rule of the grammar.
type parser struct {
	tokens []token
	next   int
	code   []Instr
	slots  map[string]int
}

func (p *parser) peek() token { return p.tokens[p.next] }

func (p *parser) advance() token {
	p.next++
	return p.tokens[p.next-1]
}

func (p *parser) at(text string) bool { return p.peek().kind == symbol && p.peek().text == text }
func (p *parser) atEnd() bool         { return p.peek().kind == end }
func (p *parser) atSeparator() bool   { return p.peek().kind == newline || p.at(";") }

// accept takes the next token if it is this symbol or keyword.
func (p *parser) accept(text string) bool {
	found := p.at(text)
	if found {
		p.next++
	}
	return found
}

// acceptOperator takes the next token if it is one of these operators.
func (p *parser) acceptOperator(operators map[string]Op) (Op, bool) {
	op, found := operators[p.peek().text]
	if found {
		p.next++
	}
	return op, found
}

func (p *parser) expect(text string) {
	if !p.accept(text) {
		p.unexpected("'" + text + "'")
	}
}

func (p *parser) unexpected(wanted string) {
	t := p.peek()
	found := "'" + t.text + "'"
	switch t.kind {
	case end:
		found = "the end of the input"
	case newline:
		found = "the end of the line"
	}
	panic(&CompileError{fmt.Sprintf("expected %s but found %s", wanted, found), t.line})
}

func (p *parser) slot(variable token) int64 {
	slot, known := p.slots[variable.text]
	if !known {
		panic(&CompileError{"undefined variable " + variable.text, variable.line})
	}
	return int64(slot)
}

// emit appends an instruction and returns its index.
func (p *parser) emit(op Op, arg int64) int {
	p.code = append(p.code, Instr{op, arg})
	return len(p.code) - 1
}

// patch makes the jump at index land on the next instruction to be emitted.
func (p *parser) patch(index int) { p.code[index].Arg = int64(len(p.code)) }

func (p *parser) statements(done func() bool) {
	for {
		for p.atSeparator() {
			p.next++
		}
		if done() {
			return
		}
		p.statement()
		if !p.atSeparator() && !p.at("}") && !p.atEnd() {
			p.unexpected("the end of the statement")
		}
	}
}

func (p *parser) block() {
	p.expect("{")
	p.statements(func() bool { return p.at("}") || p.atEnd() })
	p.expect("}")
}

func (p *parser) statement() {
	switch {
	case p.accept("let"):
		p.letStatement()
	case p.accept("print"):
		p.expression()
		p.emit(Print, 0)
	case p.accept("while"):
		p.whileStatement()
	case p.accept("if"):
		p.ifStatement()
	case p.peek().kind == name:
		variable := p.advance()
		p.expect("=")
		p.expression()
		p.emit(Store, p.slot(variable))
	default:
		p.unexpected("a statement")
	}
}

// the methods run after the keyword was taken; they panic with a *CompileError, and Compile recovers
func (p *parser) letStatement() {
	if p.peek().kind != name {
		p.unexpected("a variable name")
	}
	variable := p.advance()
	if _, declared := p.slots[variable.text]; declared {
		panic(&CompileError{variable.text + " is already declared", variable.line})
	}
	p.expect("=")
	p.expression() // before the declaration: `let x = x` is an error
	p.slots[variable.text] = len(p.slots)
	p.emit(Store, p.slot(variable))
}

func (p *parser) whileStatement() {
	start := len(p.code)
	p.expression()
	exit := p.emit(JumpIfZero, 0) // emit returns the index of the instruction
	p.block()
	p.emit(Jump, int64(start))
	p.patch(exit) // the target is the current length of the code
}

func (p *parser) ifStatement() {
	p.expression()
	skip := p.emit(JumpIfZero, 0)
	p.block()
	if !p.accept("else") {
		p.patch(skip)
		return
	}
	exit := p.emit(Jump, 0)
	p.patch(skip)
	if p.accept("if") {
		p.ifStatement()
	} else {
		p.block()
	}
	p.patch(exit)
}

func (p *parser) expression() {
	p.sum()
	op, found := p.acceptOperator(comparisons)
	if !found {
		return
	}
	p.sum()
	p.emit(op, 0)
	line := p.peek().line
	if _, chained := p.acceptOperator(comparisons); chained {
		panic(&CompileError{"comparisons cannot be chained", line})
	}
}

func (p *parser) sum()     { p.leftAssociative(sums, p.product) }
func (p *parser) product() { p.leftAssociative(products, p.unary) }

func (p *parser) leftAssociative(operators map[string]Op, operand func()) {
	operand()
	for {
		op, found := p.acceptOperator(operators)
		if !found {
			return
		}
		operand()
		p.emit(op, 0)
	}
}

func (p *parser) unary() {
	if p.accept("-") {
		p.unary()
		p.emit(Neg, 0)
		return
	}
	p.atom()
}

func (p *parser) atom() {
	switch {
	case p.accept("("):
		p.expression()
		p.expect(")")
	case p.peek().kind == number:
		value, _ := strconv.ParseInt(p.advance().text, 10, 64) // the lexer checked it
		p.emit(Push, value)
	case p.peek().kind == name:
		p.emit(Load, p.slot(p.advance()))
	default:
		p.unexpected("a number, a variable or '('")
	}
}
