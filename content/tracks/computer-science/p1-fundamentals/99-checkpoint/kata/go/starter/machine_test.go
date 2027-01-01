package machine_test

import (
	"testing"

	"dojo/machine"
)

func TestDecodeAnAddiWithANegativeImmediate(t *testing.T) {
	// 0110 001 000 111101: addi r1, r0, -3
	want := machine.Instruction{Op: machine.Addi, Rd: 1, Imm: -3}
	if got, err := machine.Decode(0x623D); err != nil || got != want {
		t.Errorf("Decode(0x623D) = %v, %v; want %v", got, err, want)
	}
	if got, err := machine.Disassemble(0x623D); err != nil || got != "addi r1, r0, -3" {
		t.Errorf("Disassemble(0x623D) = %q, %v; want addi r1, r0, -3", got, err)
	}
}

func TestRunATinyProgram(t *testing.T) {
	// li r1, 5 / addi r2, r1, -3 / halt
	result, err := machine.Run([]uint16{0x7205, 0x647D, 0x0000}, nil, machine.DefaultConfig)
	if err != nil {
		t.Fatal(err)
	}
	if want := [8]int16{0, 5, 2}; result.Registers != want {
		t.Errorf("registers = %v, want %v", result.Registers, want)
	}
	if result.Instructions != 3 || result.Cycles != 3 {
		t.Errorf("%d instructions in %d cycles, want 3 in 3", result.Instructions, result.Cycles)
	}
}
