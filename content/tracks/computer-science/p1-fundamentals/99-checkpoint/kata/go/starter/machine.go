// Package machine is a toy 16-bit load-store machine with a direct-mapped data cache and a cycle
// count.
package machine

// Decode splits a 16-bit instruction word into its fields.
func Decode(word uint16) (Instruction, error) {
	panic("todo write Decode()")
}

// Disassemble returns the assembly text of one instruction word.
func Disassemble(word uint16) (string, error) {
	panic("todo write Disassemble()")
}

// Run runs a program until halt; the result has the registers, the memory, the cycles and the
// cache statistics.
func Run(program []uint16, memory map[uint16]int16, config Config) (Result, error) {
	panic("todo write Run()")
}
