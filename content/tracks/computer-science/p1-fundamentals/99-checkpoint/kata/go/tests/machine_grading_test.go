package machine_test

import (
	"errors"
	"fmt"
	"math"
	"math/rand"
	"reflect"
	"strings"
	"testing"

	"dojo/machine"
)

func run(t *testing.T, source string, memory map[uint16]int16) machine.Result {
	t.Helper()
	result, err := machine.Run(assemble(source), memory, machine.DefaultConfig)
	if err != nil {
		t.Fatalf("Run: %v", err)
	}
	return result
}

func words(start uint16, values ...int16) map[uint16]int16 {
	memory := map[uint16]int16{}
	for i, value := range values {
		memory[start+uint16(i)] = value
	}
	return memory
}

func check[T any](t *testing.T, what string, got, want T) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", what, got, want)
	}
}

func TestDecodeAndDisassemble(t *testing.T) {
	for _, c := range []struct {
		word uint16
		want machine.Instruction
		text string
	}{
		{0x0000, machine.Instruction{}, "halt"},
		{0x1298, machine.Instruction{Op: machine.Add, Rd: 1, Rs: 2, Rt: 3}, "add r1, r2, r3"},
		{0x2E38, machine.Instruction{Op: machine.Sub, Rd: 7, Rt: 7}, "sub r7, r0, r7"},
		{0x5650, machine.Instruction{Op: machine.Slt, Rd: 3, Rs: 1, Rt: 2}, "slt r3, r1, r2"},
		{0x623D, machine.Instruction{Op: machine.Addi, Rd: 1, Imm: -3}, "addi r1, r0, -3"},
		{0x621F, machine.Instruction{Op: machine.Addi, Rd: 1, Imm: 31}, "addi r1, r0, 31"},
		{0x7738, machine.Instruction{Op: machine.Li, Rd: 3, Imm: -200}, "li r3, -200"},
		{0x76FF, machine.Instruction{Op: machine.Li, Rd: 3, Imm: 255}, "li r3, 255"},
		{0x8444, machine.Instruction{Op: machine.Load, Rd: 2, Rs: 1, Imm: 4}, "load r2, [r1+4]"},
		{0x9460, machine.Instruction{Op: machine.Store, Rd: 2, Rs: 1, Imm: -32}, "store r2, [r1-32]"},
		{0x9040, machine.Instruction{Op: machine.Store, Rs: 1}, "store r0, [r1+0]"},
		{0xA2BD, machine.Instruction{Op: machine.Beq, Rd: 1, Rs: 2, Imm: -3}, "beq r1, r2, -3"},
		{0xB005, machine.Instruction{Op: machine.Bne, Imm: 5}, "bne r0, r0, 5"},
		{0xCFFB, machine.Instruction{Op: machine.Jmp, Imm: -5}, "jmp -5"},
		{0xC7FF, machine.Instruction{Op: machine.Jmp, Imm: 2047}, "jmp 2047"},
		// bits that the format ignores
		{0x0FFF, machine.Instruction{}, "halt"},
		{0x1297, machine.Instruction{Op: machine.Add, Rd: 1, Rs: 2, Rt: 2}, "add r1, r2, r2"},
		{0x7FFF, machine.Instruction{Op: machine.Li, Rd: 7, Imm: -1}, "li r7, -1"},
	} {
		if got, err := machine.Decode(c.word); err != nil || got != c.want {
			t.Errorf("Decode(%#04x) = %+v, %v; want %+v", c.word, got, err, c.want)
		}
		if got, err := machine.Disassemble(c.word); err != nil || got != c.text {
			t.Errorf("Disassemble(%#04x) = %q, %v; want %q", c.word, got, err, c.text)
		}
	}
}

func TestDecodeRejectsInvalidOpcodes(t *testing.T) {
	for _, word := range []uint16{0xD000, 0xE123, 0xFFFF} {
		if got, err := machine.Decode(word); err == nil {
			t.Errorf("Decode(%#04x) = %v, want an error", word, got)
		}
		if got, err := machine.Disassemble(word); err == nil {
			t.Errorf("Disassemble(%#04x) = %v, want an error", word, got)
		}
	}
}

func TestDecodeMatchesTheAssemblerOnRandomInstructions(t *testing.T) {
	random := rand.New(rand.NewSource(16))
	for round := range 500 {
		rd, rs, rt, k := random.Intn(8), random.Intn(8), random.Intn(8), random.Intn(64)-32
		line := []string{
			fmt.Sprintf("add r%d, r%d, r%d", rd, rs, rt),
			fmt.Sprintf("or r%d, r%d, r%d", rd, rs, rt),
			fmt.Sprintf("addi r%d, r%d, %d", rd, rs, k),
			fmt.Sprintf("load r%d, [r%d%+d]", rd, rs, k),
			fmt.Sprintf("bne r%d, r%d, %d", rd, rs, k),
		}[round%5]
		if got, err := machine.Disassemble(assemble(line)[0]); err != nil || got != line {
			t.Fatalf("got %q, %v; want %q", got, err, line)
		}
	}
}

const sumSource = `
        li r1, 100        # pointer to the array
        li r2, 10         # count
        li r3, 0          # sum
loop:
        beq r2, r0, done
        load r4, [r1+0]
        add r3, r3, r4
        addi r1, r1, 1
        addi r2, r2, -1
        jmp loop
done:
        store r3, [r0+31]
        halt
`

func TestSumOfAnArray(t *testing.T) {
	result := run(t, sumSource, words(100, 5, -3, 12, 7, 0, 1, 1, 2, 3, 100))
	check(t, "registers", result.Registers, [8]int16{0, 110, 0, 128, 100})
	check(t, "word 31", result.Memory[31], 128)
}

func TestSumCountsInstructionsCyclesAndCacheUse(t *testing.T) {
	result := run(t, sumSource, words(100, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1))
	check(t, "instructions", result.Instructions, 66)
	// 10 loads over lines 25, 26, 27: 3 misses and 7 hits; the store to word 31 misses
	check(t, "misses and hits", [2]int{result.CacheMisses, result.CacheHits}, [2]int{4, 7})
	// 66 base cycles + 11 taken branches × 2 + 4 misses × 10 + 7 hits × 1
	check(t, "cycles", result.Cycles, 66+22+40+7)
}

func TestTraceListsTheExecutedPCs(t *testing.T) {
	result := run(t, "li r1, 1\nbne r1, r0, end\nli r2, 9\nend:\nhalt", nil)
	check(t, "trace", result.Trace, []int{0, 1, 3})
	check(t, "registers", result.Registers, [8]int16{0, 1})
}

func TestR0IsAlwaysZero(t *testing.T) {
	result := run(t, "li r0, 5\naddi r1, r0, 1\nadd r0, r1, r1\nload r0, [r0+9]\nadd r2, r0, r0\nhalt", words(9, 7))
	check(t, "registers", result.Registers, [8]int16{0, 1})
}

func TestArithmeticWrapsAt16Bits(t *testing.T) {
	result := run(t, "li r1, 1\n"+strings.Repeat("add r1, r1, r1\n", 15)+"add r2, r1, r1\naddi r3, r1, -1\nhalt", nil)
	check(t, "registers", result.Registers, [8]int16{0, -32768, 0, 32767})
}

func TestSignedComparisonsAndLogic(t *testing.T) {
	result := run(t, `
		li r1, -1
		li r2, 1
		slt r3, r1, r2
		slt r4, r2, r1
		and r5, r1, r2
		or r6, r0, r1
		sub r7, r2, r1
		halt
	`, nil)
	check(t, "registers", result.Registers, [8]int16{0, -1, 1, 1, 0, 1, -1, 2})
}

func TestOnlyNonZeroWordsAreReturned(t *testing.T) {
	memory := words(4, 1234, math.MinInt16)
	result := run(t, "li r1, -7\nstore r1, [r0+3]\nload r2, [r0+5]\nstore r0, [r0+4]\nhalt", memory)
	check(t, "r2", result.Registers[2], math.MinInt16)
	check(t, "memory", result.Memory, map[uint16]int16{3: -7, 5: math.MinInt16})
	check(t, "the caller's map", memory, words(4, 1234, math.MinInt16))
}

func TestAddressesWrapAroundThe16BitSpace(t *testing.T) {
	check(t, "memory", run(t, "li r1, -1\nstore r1, [r1+2]\nhalt", nil).Memory, words(1, -1))
	check(t, "memory", run(t, "li r1, 5\nstore r1, [r0-1]\nhalt", nil).Memory, words(0xFFFF, 5))
}

func TestTakenBranchesCostTwoExtraCycles(t *testing.T) {
	for source, want := range map[string]int{
		"li r1, 1\nbeq r1, r0, 0\nhalt": 3, "li r1, 1\nbne r1, r0, 0\nhalt": 5, "jmp 0\nhalt": 4,
	} {
		check(t, source, run(t, source, nil).Cycles, want)
	}
}

func TestConflictingAddressesMissInASmallCache(t *testing.T) {
	program := assemble(`
        li r1, 10
loop:
        load r2, [r0+0]
        load r3, [r0+16]
        addi r1, r1, -1
        bne r1, r0, loop
        halt
	`)
	small, errSmall := machine.Run(program, nil, machine.Config{CacheLines: 4, LineWords: 4, MaxSteps: 1000})
	large, errLarge := machine.Run(program, nil, machine.Config{CacheLines: 8, LineWords: 4, MaxSteps: 1000})
	if errSmall != nil || errLarge != nil {
		t.Fatal(errSmall, errLarge)
	}
	check(t, "small cache", [2]int{small.CacheHits, small.CacheMisses}, [2]int{0, 20})
	check(t, "large cache", [2]int{large.CacheHits, large.CacheMisses}, [2]int{18, 2})
	check(t, "cycles saved", small.Cycles-large.Cycles, 18*9)
}

func TestTheShapeOfTheCacheIsValidated(t *testing.T) {
	for _, shape := range [][2]int{{3, 4}, {4, 0}, {0, 4}, {4, 6}, {-4, 4}} {
		config := machine.Config{CacheLines: shape[0], LineWords: shape[1], MaxSteps: 10}
		if _, err := machine.Run([]uint16{0}, nil, config); err == nil {
			t.Errorf("a cache of %d lines of %d words: want an error", shape[0], shape[1])
		}
	}
}

func TestProgramsThatCannotRun(t *testing.T) {
	for _, c := range []struct {
		name, source string
		maxSteps     int
	}{
		{"past the end", "li r1, 1", 10},
		{"before the start", "jmp -3\nhalt", 10},
		{"an endless loop", "loop:\njmp loop\nhalt", 1000},
		{"one step too many", "li r1, 1\nli r2, 2\nhalt", 2},
	} {
		_, err := machine.Run(assemble(c.source), nil, machine.Config{CacheLines: 4, LineWords: 4, MaxSteps: c.maxSteps})
		if !errors.Is(err, machine.ErrMachine) {
			t.Errorf("%s: got error %v, want one that wraps ErrMachine", c.name, err)
		}
	}
	result, err := machine.Run(assemble("li r1, 1\nli r2, 2\nhalt"), nil, machine.Config{CacheLines: 4, LineWords: 4, MaxSteps: 3})
	if err != nil || result.Instructions != 3 {
		t.Errorf("3 instructions with a limit of 3: got %d, %v", result.Instructions, err)
	}
}

func TestAnInvalidWordAnywhereIsRejectedBeforeRunning(t *testing.T) {
	if _, err := machine.Run([]uint16{0x0000, 0xE000}, nil, machine.DefaultConfig); err == nil {
		t.Error("want an error for the word 0xE000")
	}
}

func TestFactorialByRepeatedAddition(t *testing.T) {
	result := run(t, `
        li r1, 7            # n
        li r2, 1            # result
outer:
        beq r1, r0, done
        li r3, 0            # product = result * n by repeated addition
        or r4, r1, r0       # counter = n
inner:
        add r3, r3, r2
        addi r4, r4, -1
        bne r4, r0, inner
        or r2, r3, r0
        addi r1, r1, -1
        jmp outer
done:
        store r2, [r0+0]
        halt
	`, nil)
	check(t, "memory", result.Memory, words(0, 5040))
	check(t, "misses", result.CacheMisses, 1)
}

func TestBubbleSortInMemory(t *testing.T) {
	result := run(t, `
        li r7, 8           # n
pass:
        li r6, 0           # swapped = false
        li r1, 64          # i = base
        addi r5, r7, -1    # comparisons left
step:
        beq r5, r0, check
        load r2, [r1+0]
        load r3, [r1+1]
        slt r4, r3, r2
        beq r4, r0, next
        store r3, [r1+0]
        store r2, [r1+1]
        li r6, 1
next:
        addi r1, r1, 1
        addi r5, r5, -1
        jmp step
check:
        bne r6, r0, pass
        halt
	`, words(64, 9, -4, 300, 0, 7, -255, 12, 1))
	var sorted []int16
	for address := uint16(64); address < 72; address++ {
		sorted = append(sorted, result.Memory[address])
	}
	check(t, "sorted", sorted, []int16{-255, -4, 0, 1, 7, 9, 12, 300})
}
