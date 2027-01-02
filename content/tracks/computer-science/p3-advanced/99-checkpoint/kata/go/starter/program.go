package checker

import (
	"errors"
	"fmt"
	"slices"
)

// An Operand is a Lit or a Reg.
type Operand interface{ isOperand() }

// A Lit is a number.
type Lit int

// A Reg is the name of one of the thread's registers.
type Reg string

func (Lit) isOperand() {}
func (Reg) isOperand() {}

// A Comparison is how JumpIf compares its register with its operand.
type Comparison string

const (
	Equal          Comparison = "=="
	NotEqual       Comparison = "!="
	Less           Comparison = "<"
	GreaterOrEqual Comparison = ">="
)

// An Instr is one atomic step of a thread: one of the structs below.
type Instr interface{ isInstr() }

// A Thread is the code of one thread.
type Thread []Instr

type (
	Load  struct{ Register, Variable string }
	Store struct {
		Variable string
		Operand  Operand
	}
	Assign struct {
		Register string
		Operand  Operand
	}
	Add struct {
		Register string
		Operand  Operand
	}
	Cas struct {
		Register, Variable    string
		Expected, Replacement Operand
	}
	Lock   struct{ Name string }
	Unlock struct{ Name string }
	Jump   struct{ Target int }
	JumpIf struct {
		Register   string
		Comparison Comparison
		Operand    Operand
		Target     int
	}
	Critical struct{}
)

func (Load) isInstr()     {}
func (Store) isInstr()    {}
func (Assign) isInstr()   {}
func (Add) isInstr()      {}
func (Cas) isInstr()      {}
func (Lock) isInstr()     {}
func (Unlock) isInstr()   {}
func (Jump) isInstr()     {}
func (JumpIf) isInstr()   {}
func (Critical) isInstr() {}

// A State is one global state: every thread's program counter and registers, the shared
// variables, and which thread holds each lock that is taken. None of its maps is nil.
type State struct {
	PCs       []int
	Registers []map[string]int
	Shared    map[string]int
	Holders   map[string]int
}

// Key is the same text for equal states: fmt prints the entries of a map in the order of its keys.
func (s State) Key() string { return fmt.Sprintf("%#v", s) }

// A Schedule is the number of the thread that runs at each step.
type Schedule []int

// A Report is what an exploration found.
type Report struct {
	States    int
	Finals    []State
	Violation *Schedule
	Deadlock  *Schedule
}

// FinalValues returns, in order, the values that a shared variable can have when every thread has
// finished.
func (r Report) FinalValues(variable string) []int {
	var values []int
	for _, state := range r.Finals {
		values = append(values, state.Shared[variable])
	}
	slices.Sort(values)
	return slices.Compact(values)
}

// ErrProgram is wrapped when a thread does something the machine forbids, such as releasing a lock
// it does not hold.
var ErrProgram = errors.New("program error")

// ErrTooManyStates is wrapped when an exploration reaches more states than it may visit.
var ErrTooManyStates = errors.New("too many states")
