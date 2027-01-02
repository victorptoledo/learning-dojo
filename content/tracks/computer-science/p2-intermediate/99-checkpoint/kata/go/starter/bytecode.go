package script

import (
	"errors"
	"fmt"
)

// An Op is an operation of the stack machine.
type Op uint8

const (
	Push  Op = iota // push Arg
	Load            // push the value of variable slot Arg
	Store           // pop a value into variable slot Arg

	// pop b, pop a, push a op b
	Add
	Sub
	Mul
	Div
	Mod

	// pop b, pop a, push 1 if the comparison holds, else 0
	Lt
	Le
	Gt
	Ge
	Eq
	Ne

	Neg        // pop a, push -a
	Print      // pop a value and append it to the output
	Jump       // continue at instruction Arg
	JumpIfZero // pop a value; if it is 0, continue at instruction Arg
)

var opNames = [...]string{
	"Push", "Load", "Store", "Add", "Sub", "Mul", "Div", "Mod", "Lt", "Le", "Gt", "Ge", "Eq", "Ne", "Neg", "Print",
	"Jump", "JumpIfZero",
}

func (op Op) String() string {
	if int(op) < len(opNames) {
		return opNames[op]
	}
	return fmt.Sprintf("Op(%d)", uint8(op))
}

// An Instr is one instruction; Arg is 0 for the operations that take no argument.
type Instr struct {
	Op  Op
	Arg int64
}

func (i Instr) String() string {
	switch i.Op {
	case Push, Load, Store, Jump, JumpIfZero:
		return fmt.Sprintf("%v %d", i.Op, i.Arg)
	}
	return i.Op.String()
}

// A CompileError is a lexical, syntax or name error, with the 1-based line where it was found.
type CompileError struct {
	Message string
	Line    int
}

func (e *CompileError) Error() string { return fmt.Sprintf("line %d: %s", e.Line, e.Message) }

// ErrVM is wrapped when a program fails while it runs: a division by zero, a broken stack, too
// many steps.
var ErrVM = errors.New("the program failed")
