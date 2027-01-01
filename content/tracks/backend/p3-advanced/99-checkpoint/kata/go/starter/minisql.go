package statements

import (
	"cmp"
	"context"
	"database/sql/driver"
	"errors"
	"fmt"
	"io"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"sync"
)

// A database/sql driver with one table in memory, so that the kata needs no database server. You do
// not have to read it. It knows one statement, with ? for the parameters:
//
//	select <columns> from entries where <condition> order by <expressions> limit <number>
//
// A condition has and, or, not, parentheses, = <> < <= > >=, and like with escape. An expression can
// also have lower(...) and ||. As in PostgreSQL, like minds the case.

type entry map[string]any

type entriesTable struct {
	mu   sync.Mutex
	rows []entry
}

func (t *entriesTable) add(accountID int64, bookedOn, description string, amount int64) {
	t.mu.Lock()
	defer t.mu.Unlock()
	t.rows = append(t.rows, entry{
		"id": int64(len(t.rows) + 1), "account_id": accountID, "booked_on": bookedOn,
		"description": description, "amount": amount,
	})
}

// The interfaces of database/sql/driver.

func (t *entriesTable) Connect(context.Context) (driver.Conn, error) { return connection{t}, nil }
func (t *entriesTable) Driver() driver.Driver                        { return nil }

type connection struct{ table *entriesTable }

func (c connection) Prepare(query string) (driver.Stmt, error) { return statement{c.table, query}, nil }
func (c connection) Close() error                              { return nil }
func (c connection) Begin() (driver.Tx, error) {
	return nil, errors.New("minisql: no transactions")
}

type statement struct {
	table *entriesTable
	query string
}

func (s statement) Close() error  { return nil }
func (s statement) NumInput() int { return -1 } // checked while parsing
func (s statement) Exec([]driver.Value) (driver.Result, error) {
	return nil, errors.New("minisql: only select")
}

func (s statement) Query(args []driver.Value) (driver.Rows, error) {
	s.table.mu.Lock()
	defer s.table.mu.Unlock()
	return runSelect(s.query, args, s.table.rows)
}

type resultRows struct {
	columns []string
	rows    []entry
}

func (r *resultRows) Columns() []string { return r.columns }
func (r *resultRows) Close() error      { return nil }
func (r *resultRows) Next(dest []driver.Value) error {
	if len(r.rows) == 0 {
		return io.EOF
	}
	for i, column := range r.columns {
		dest[i] = r.rows[0][column]
	}
	r.rows = r.rows[1:]
	return nil
}

// The SQL.

var (
	sqlToken    = regexp.MustCompile(`^\s*(--[^\n]*|'(?:[^']|'')*'|[A-Za-z_]\w*|\d+|<>|!=|<=|>=|\|\||[-=<>(),?])`)
	columnNames = []string{"id", "account_id", "booked_on", "description", "amount"}
)

type syntaxError string

// expression computes a value (an int64, a string or a bool) for a row.
type expression func(row entry) any

type sqlParser struct {
	tokens []string
	args   []driver.Value
	used   int
}

func runSelect(query string, args []driver.Value, table []entry) (_ driver.Rows, err error) {
	defer func() {
		if problem, ok := recover().(syntaxError); ok {
			err = fmt.Errorf("minisql: %s in: %s", string(problem), query)
		}
	}()
	p := &sqlParser{args: args}
	for rest := strings.TrimSpace(query); rest != ""; rest = strings.TrimSpace(rest) {
		match := sqlToken.FindStringSubmatch(rest)
		if match == nil {
			panic(syntaxError("syntax error near " + rest))
		}
		if !strings.HasPrefix(match[1], "--") {
			p.tokens = append(p.tokens, match[1])
		}
		rest = rest[len(match[0]):]
	}

	result := &resultRows{}
	p.expect("select")
	for {
		column := strings.ToLower(p.next())
		if !slices.Contains(columnNames, column) {
			panic(syntaxError("no column " + column))
		}
		result.columns = append(result.columns, column)
		if !p.accept(",") {
			break
		}
	}
	p.expect("from")
	p.expect("entries")
	where := expression(func(entry) any { return true })
	if p.accept("where") {
		where = p.condition()
	}
	type key struct {
		value expression
		sign  int
	}
	var keys []key
	if p.accept("order") {
		p.expect("by")
		for {
			value, sign := p.operand(), 1
			if p.accept("desc") {
				sign = -1
			} else {
				p.accept("asc")
			}
			keys = append(keys, key{value, sign})
			if !p.accept(",") {
				break
			}
		}
	}
	limit := int64(len(table))
	if p.accept("limit") {
		limit, _ = p.operand()(nil).(int64)
	}
	if len(p.tokens) > 0 {
		panic(syntaxError("syntax error near " + p.tokens[0]))
	}
	if p.used != len(args) {
		panic(syntaxError(fmt.Sprintf("%d parameters for %d ?", len(args), p.used)))
	}

	for _, row := range table {
		if where(row) == true {
			result.rows = append(result.rows, row)
		}
	}
	slices.SortStableFunc(result.rows, func(a, b entry) int {
		for _, key := range keys {
			if order := key.sign * compareValues(key.value(a), key.value(b)); order != 0 {
				return order
			}
		}
		return 0
	})
	result.rows = result.rows[:min(int64(len(result.rows)), max(limit, 0))]
	return result, nil
}

func (p *sqlParser) next() string {
	if len(p.tokens) == 0 {
		panic(syntaxError("unexpected end"))
	}
	token := p.tokens[0]
	p.tokens = p.tokens[1:]
	return token
}

func (p *sqlParser) accept(word string) bool {
	if len(p.tokens) == 0 || !strings.EqualFold(p.tokens[0], word) {
		return false
	}
	p.tokens = p.tokens[1:]
	return true
}

func (p *sqlParser) expect(word string) {
	if !p.accept(word) {
		panic(syntaxError("no " + word))
	}
}

func (p *sqlParser) condition() expression {
	left := p.conjunction()
	for p.accept("or") {
		a, b := left, p.conjunction()
		left = func(row entry) any { return a(row) == true || b(row) == true }
	}
	return left
}

func (p *sqlParser) conjunction() expression {
	left := p.comparison()
	for p.accept("and") {
		a, b := left, p.comparison()
		left = func(row entry) any { return a(row) == true && b(row) == true }
	}
	return left
}

func (p *sqlParser) comparison() expression {
	if p.accept("not") {
		inner := p.comparison()
		return func(row entry) any { return inner(row) != true }
	}
	left := p.operand()
	for operator, holds := range map[string]func(order int) bool{
		"=":  func(order int) bool { return order == 0 },
		"<>": func(order int) bool { return order != 0 },
		"!=": func(order int) bool { return order != 0 },
		"<":  func(order int) bool { return order < 0 },
		"<=": func(order int) bool { return order <= 0 },
		">":  func(order int) bool { return order > 0 },
		">=": func(order int) bool { return order >= 0 },
	} {
		if p.accept(operator) {
			right := p.operand()
			return func(row entry) any { return holds(compareValues(left(row), right(row))) }
		}
	}
	negated := p.accept("not")
	if !p.accept("like") {
		if negated {
			panic(syntaxError("no like after not"))
		}
		return left
	}
	pattern, escape := p.operand(), expression(func(entry) any { return "" })
	if p.accept("escape") {
		escape = p.operand()
	}
	return func(row entry) any {
		matched := like(fmt.Sprint(left(row)), fmt.Sprint(pattern(row)), fmt.Sprint(escape(row)))
		return matched != negated
	}
}

func (p *sqlParser) operand() expression {
	left := p.term()
	for p.accept("||") {
		a, b := left, p.term()
		left = func(row entry) any { return fmt.Sprint(a(row)) + fmt.Sprint(b(row)) }
	}
	return left
}

func (p *sqlParser) term() expression {
	constant := func(value any) expression { return func(entry) any { return value } }
	token := p.next()
	switch name := strings.ToLower(token); {
	case token == "(":
		inner := p.condition()
		p.expect(")")
		return inner
	case token == "?":
		if p.used == len(p.args) {
			panic(syntaxError("no parameter for a ?"))
		}
		p.used++
		return constant(p.args[p.used-1])
	case token == "-":
		inner := p.term()
		return func(row entry) any {
			number, _ := inner(row).(int64)
			return -number
		}
	case token[0] == '\'':
		return constant(strings.ReplaceAll(token[1:len(token)-1], "''", "'"))
	case token[0] >= '0' && token[0] <= '9':
		number, err := strconv.ParseInt(token, 10, 64)
		if err != nil {
			panic(syntaxError("bad number " + token))
		}
		return constant(number)
	case name == "lower":
		p.expect("(")
		inner := p.operand()
		p.expect(")")
		return func(row entry) any { return strings.ToLower(fmt.Sprint(inner(row))) }
	case slices.Contains(columnNames, name):
		return func(row entry) any { return row[name] }
	default:
		panic(syntaxError("no column " + token))
	}
}

func compareValues(a, b any) int {
	x, xIsNumber := a.(int64)
	y, yIsNumber := b.(int64)
	if xIsNumber && yIsNumber {
		return cmp.Compare(x, y)
	}
	return cmp.Compare(fmt.Sprint(a), fmt.Sprint(b))
}

func like(text, pattern, escape string) bool {
	var expr strings.Builder
	escaped := false
	for _, char := range pattern {
		switch {
		case !escaped && string(char) == escape:
			escaped = true
			continue
		case !escaped && char == '%':
			expr.WriteString(".*")
		case !escaped && char == '_':
			expr.WriteString(".")
		default:
			expr.WriteString(regexp.QuoteMeta(string(char)))
		}
		escaped = false
	}
	return regexp.MustCompile(`(?s)^` + expr.String() + `$`).MatchString(text)
}
