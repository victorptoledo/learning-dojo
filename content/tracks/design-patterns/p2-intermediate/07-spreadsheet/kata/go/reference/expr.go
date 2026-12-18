package sheet

// Expr is a parsed formula: each kind of expression is its own type (Interpreter).
type Expr interface {
	Eval(cells func(name string) float64) float64
	// Refs are the cells the expression reads, each once, in any order.
	Refs() []string
}

type num struct{ value float64 }

func (n num) Eval(func(string) float64) float64 { return n.value }
func (n num) Refs() []string                    { return nil }

type ref struct{ name string }

func (r ref) Eval(cells func(string) float64) float64 { return cells(r.name) }
func (r ref) Refs() []string                          { return []string{r.name} }

type binary struct {
	op          byte
	left, right Expr
}

func (b binary) Eval(cells func(string) float64) float64 {
	x, y := b.left.Eval(cells), b.right.Eval(cells)
	switch b.op {
	case '+':
		return x + y
	case '-':
		return x - y
	case '*':
		return x * y
	default:
		return x / y
	}
}

func (b binary) Refs() []string { return union(b.left.Refs(), b.right.Refs()) }

type sum struct{ cells Range }

func (s sum) Eval(cells func(string) float64) float64 {
	total := 0.0
	for name := range s.cells.All() {
		total += cells(name)
	}
	return total
}

func (s sum) Refs() []string {
	var names []string
	for name := range s.cells.All() {
		names = append(names, name)
	}
	return names
}

func union(a, b []string) []string {
	seen := map[string]bool{}
	var out []string
	for _, name := range append(append([]string{}, a...), b...) {
		if !seen[name] {
			seen[name] = true
			out = append(out, name)
		}
	}
	return out
}
