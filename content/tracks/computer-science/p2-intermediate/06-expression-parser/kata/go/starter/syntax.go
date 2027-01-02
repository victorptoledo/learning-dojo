package expr

import (
	"errors"
	"fmt"
	"math"
	"slices"
)

// A Kind is the class of a token.
type Kind string

const (
	Number Kind = "number"
	Ident  Kind = "ident"
	Op     Kind = "op"
	EOF    Kind = "eof"
)

// A Token is a piece of the source; Pos is the offset of its first byte.
type Token struct {
	Kind Kind
	Text string
	Pos  int
}

// A Node is a node of the syntax tree: Num, Var, Neg, Binary or Call.
type Node interface{ isNode() }

type (
	Num    struct{ Value float64 }
	Var    struct{ Name string }
	Neg    struct{ Operand Node }
	Binary struct {
		Op          string
		Left, Right Node
	}
	Call struct {
		Name string
		Args []Node
	}
)

func (Num) isNode()    {}
func (Var) isNode()    {}
func (Neg) isNode()    {}
func (Binary) isNode() {}
func (Call) isNode()   {}

// A ParseError says where the source stops being an expression.
type ParseError struct {
	Message string
	Pos     int
}

func (e *ParseError) Error() string {
	return fmt.Sprintf("%s at position %d", e.Message, e.Pos)
}

// ErrEval is wrapped by every error of Evaluate.
var ErrEval = errors.New("cannot evaluate")

// A Builtin is a function of MinArgs to MaxArgs numbers.
type Builtin struct {
	MinArgs, MaxArgs int
	Apply            func(args ...float64) float64
}

// Builtins are the functions an expression can call.
var Builtins = map[string]Builtin{
	"abs":  {1, 1, func(args ...float64) float64 { return math.Abs(args[0]) }},
	"sqrt": {1, 1, func(args ...float64) float64 { return math.Sqrt(args[0]) }},
	"min":  {1, math.MaxInt, func(args ...float64) float64 { return slices.Min(args) }},
	"max":  {1, math.MaxInt, func(args ...float64) float64 { return slices.Max(args) }},
}
