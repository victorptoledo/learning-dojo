// Package machine is a toy 16-bit load-store machine with a direct-mapped data cache and a cycle
// count.
package machine

import "fmt"

// Decode splits a 16-bit instruction word into its fields.
func Decode(word uint16) (Instruction, error) {
	op := Op(word >> 12)
	rd, rs := int(word>>9&7), int(word>>6&7)
	switch {
	case op == Halt:
		return Instruction{}, nil
	case op <= Slt:
		return Instruction{Op: op, Rd: rd, Rs: rs, Rt: int(word >> 3 & 7)}, nil
	case op == Li:
		return Instruction{Op: op, Rd: rd, Imm: signExtend(word, 9)}, nil
	case op < Jmp:
		return Instruction{Op: op, Rd: rd, Rs: rs, Imm: signExtend(word, 6)}, nil
	case op == Jmp:
		return Instruction{Op: op, Imm: signExtend(word, 12)}, nil
	}
	return Instruction{}, fmt.Errorf("invalid opcode %d in %#04x", word>>12, word)
}

// Disassemble returns the assembly text of one instruction word.
func Disassemble(word uint16) (string, error) {
	i, err := Decode(word)
	if err != nil {
		return "", err
	}
	switch i.Op {
	case Halt:
		return "halt", nil
	case Jmp:
		return fmt.Sprintf("jmp %d", i.Imm), nil
	case Li:
		return fmt.Sprintf("li r%d, %d", i.Rd, i.Imm), nil
	case Load, Store:
		return fmt.Sprintf("%v r%d, [r%d%+d]", i.Op, i.Rd, i.Rs, i.Imm), nil
	case Addi, Beq, Bne:
		return fmt.Sprintf("%v r%d, r%d, %d", i.Op, i.Rd, i.Rs, i.Imm), nil
	}
	return fmt.Sprintf("%v r%d, r%d, r%d", i.Op, i.Rd, i.Rs, i.Rt), nil
}

// Run runs a program until halt; the result has the registers, the memory, the cycles and the
// cache statistics.
func Run(program []uint16, memory map[uint16]int16, config Config) (Result, error) {
	if !powerOfTwo(config.CacheLines) || !powerOfTwo(config.LineWords) {
		return Result{}, fmt.Errorf("a cache of %d lines of %d words: not powers of two", config.CacheLines, config.LineWords)
	}
	code := make([]Instruction, len(program))
	for pc, word := range program {
		var err error
		if code[pc], err = Decode(word); err != nil {
			return Result{}, fmt.Errorf("word %d: %w", pc, err)
		}
	}
	var words [1 << 16]int16
	for address, value := range memory {
		words[address] = value
	}
	slots := make([]int, config.CacheLines)
	for slot := range slots {
		slots[slot] = -1
	}
	var result Result
	r := &result.Registers

	// cell is the word at an address, after its line went through the cache.
	cell := func(address uint16) *int16 {
		line := int(address) / config.LineWords
		if slot := &slots[line%len(slots)]; *slot == line {
			result.CacheHits++
			result.Cycles++
		} else {
			result.CacheMisses++
			result.Cycles += 10
			*slot = line
		}
		return &words[address]
	}

	for pc := 0; ; {
		if pc < 0 || pc >= len(code) {
			return Result{}, fmt.Errorf("%w: pc %d is outside the program", ErrMachine, pc)
		}
		if result.Instructions == config.MaxSteps {
			return Result{}, fmt.Errorf("%w: no halt after %d instructions", ErrMachine, config.MaxSteps)
		}
		i := code[pc]
		result.Trace = append(result.Trace, pc)
		result.Instructions++
		result.Cycles++
		pc++
		if i.Op == Halt {
			break
		}
		a, b := r[i.Rs], r[i.Rt]
		taken := i.Op == Jmp || i.Op == Beq && r[i.Rd] == a || i.Op == Bne && r[i.Rd] != a
		if taken {
			pc += int(i.Imm)
			result.Cycles += 2
		}
		switch i.Op {
		case Add:
			r[i.Rd] = a + b // int16 wraps
		// ... the other instructions
		case Sub:
			r[i.Rd] = a - b
		case And:
			r[i.Rd] = a & b
		case Or:
			r[i.Rd] = a | b
		case Slt:
			r[i.Rd] = 0
			if a < b {
				r[i.Rd] = 1
			}
		case Addi:
			r[i.Rd] = a + i.Imm
		case Li:
			r[i.Rd] = i.Imm
		case Load:
			r[i.Rd] = *cell(uint16(a + i.Imm))
		case Store:
			*cell(uint16(a + i.Imm)) = r[i.Rd]
		}
		r[0] = 0
	}

	result.Memory = map[uint16]int16{}
	for address, value := range words {
		if value != 0 {
			result.Memory[uint16(address)] = value
		}
	}
	return result, nil
}

func signExtend(value uint16, bits int) int16 {
	return int16(value<<(16-bits)) >> (16 - bits)
}

func powerOfTwo(n int) bool { return n > 0 && n&(n-1) == 0 }
