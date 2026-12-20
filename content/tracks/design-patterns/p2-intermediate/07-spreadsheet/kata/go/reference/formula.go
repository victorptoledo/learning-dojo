package sheet

import (
	"fmt"
	"regexp"
	"strconv"
	"strings"
)

var (
	refPattern    = regexp.MustCompile(`^[A-Z][1-9][0-9]?$`)
	numberPattern = regexp.MustCompile(`^[0-9]+(\.[0-9]+)?`)
)

type parser struct {
	text string
	pos  int
}

// Parse turns formula text (without the leading '=') into an expression tree.
func Parse(text string) (expr Expr, err error) {
	p := &parser{text: text}
	defer func() {
		if r := recover(); r != nil {
			e, ok := r.(parseError)
			if !ok {
				panic(r)
			}
			expr, err = nil, e
		}
	}()
	expr = p.expr()
	p.skip()
	if p.pos != len(text) {
		p.fail()
	}
	return expr, nil
}

type parseError struct{ text string }

func (e parseError) Error() string { return e.text }

func (p *parser) fail() {
	panic(parseError{fmt.Sprintf("cannot read the formula %q at position %d", p.text, p.pos)})
}

func (p *parser) skip() {
	for p.pos < len(p.text) && p.text[p.pos] == ' ' {
		p.pos++
	}
}

func (p *parser) peek() byte {
	p.skip()
	if p.pos < len(p.text) {
		return p.text[p.pos]
	}
	return 0
}

func (p *parser) expect(c byte) {
	if p.peek() != c {
		p.fail()
	}
	p.pos++
}

func (p *parser) expr() Expr {
	left := p.term()
	for c := p.peek(); c == '+' || c == '-'; c = p.peek() {
		p.pos++
		left = binary{op: c, left: left, right: p.term()}
	}
	return left
}

func (p *parser) term() Expr {
	left := p.factor()
	for c := p.peek(); c == '*' || c == '/'; c = p.peek() {
		p.pos++
		left = binary{op: c, left: left, right: p.factor()}
	}
	return left
}

func (p *parser) factor() Expr {
	c := p.peek()
	switch {
	case c == '(':
		p.pos++
		inner := p.expr()
		p.expect(')')
		return inner
	case c >= '0' && c <= '9':
		number := numberPattern.FindString(p.text[p.pos:])
		p.pos += len(number)
		if p.pos < len(p.text) && p.text[p.pos] == '.' {
			p.fail()
		}
		value, _ := strconv.ParseFloat(number, 64)
		return num{value}
	case strings.HasPrefix(p.text[p.pos:], "SUM("):
		p.pos += 4
		first := p.ref()
		p.expect(':')
		last := p.ref()
		p.expect(')')
		cells, err := ParseRange(first + ":" + last)
		if err != nil {
			p.fail()
		}
		return sum{cells}
	default:
		return ref{p.ref()}
	}
}

func (p *parser) ref() string {
	p.skip()
	end := p.pos
	for end < len(p.text) && isAlnum(p.text[end]) {
		end++
	}
	name := p.text[p.pos:end]
	if !refPattern.MatchString(name) {
		p.fail()
	}
	p.pos = end
	return name
}

func isAlnum(c byte) bool {
	return c >= '0' && c <= '9' || c >= 'A' && c <= 'Z' || c >= 'a' && c <= 'z'
}
