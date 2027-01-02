package machine

import (
	"errors"
	"fmt"
)

// An Op is an operation; its value is the opcode.
type Op uint8

const (
	Halt Op = iota
	Add
	Sub
	And
	Or
	Slt
	Addi
	Li
	Load
	Store
	Beq
	Bne
	Jmp
)

var opNames = [...]string{
	"halt", "add", "sub", "and", "or", "slt", "addi", "li", "load", "store", "beq", "bne", "jmp",
}

func (op Op) String() string {
	if int(op) < len(opNames) {
		return opNames[op]
	}
	return fmt.Sprintf("op(%d)", uint8(op))
}

// An Instruction is a decoded word; the fields that an operation does not use are 0.
type Instruction struct {
	Op         Op
	Rd, Rs, Rt int
	Imm        int16
}

// A Config is the shape of the cache, and how many instructions a program may run.
type Config struct {
	CacheLines, LineWords int
	MaxSteps              int
}

// DefaultConfig is a cache of 4 lines of 4 words.
var DefaultConfig = Config{CacheLines: 4, LineWords: 4, MaxSteps: 100_000}

// A Result is the state of the machine after the program halted, and what it cost to get there.
type Result struct {
	Registers    [8]int16
	Memory       map[uint16]int16
	Cycles       int
	Instructions int
	CacheHits    int
	CacheMisses  int
	Trace        []int
}

// ErrMachine is wrapped when a program does something the machine cannot do.
var ErrMachine = errors.New("machine error")
