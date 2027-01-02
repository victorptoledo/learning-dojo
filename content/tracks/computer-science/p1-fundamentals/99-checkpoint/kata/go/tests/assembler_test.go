package machine_test

import (
	"fmt"
	"regexp"
	"slices"
	"strconv"
	"strings"
)

var mnemonics = []string{"halt", "add", "sub", "and", "or", "slt", "addi", "li", "load", "store", "beq", "bne", "jmp"}

var parts = regexp.MustCompile(`[a-z]+[0-9]*|[+-]?[0-9]+`)

// assemble is a small assembler: one instruction per line, "label:" lines, "#" comments.
func assemble(source string) []uint16 {
	labels := map[string]int{}
	var code [][]string
	for _, line := range strings.Split(source, "\n") {
		line, _, _ = strings.Cut(line, "#")
		line = strings.TrimSpace(line)
		if label, isLabel := strings.CutSuffix(line, ":"); isLabel {
			labels[label] = len(code)
		} else if line != "" {
			code = append(code, parts.FindAllString(line, -1))
		}
	}

	register := func(text string) uint16 {
		n, err := strconv.Atoi(text[1:])
		if err != nil {
			panic(err)
		}
		return uint16(n)
	}
	immediate := func(text string, pc, bits int) uint16 {
		value, err := strconv.Atoi(text)
		if target, isLabel := labels[text]; isLabel {
			value, err = target-(pc+1), nil
		}
		if limit := 1 << (bits - 1); err != nil || value < -limit || value >= limit {
			panic(fmt.Sprintf("%s does not fit in %d bits", text, bits))
		}
		return uint16(value) & (1<<bits - 1)
	}

	words := make([]uint16, len(code))
	for pc, line := range code {
		word := uint16(slices.Index(mnemonics, line[0])) << 12
		switch line[0] {
		case "halt":
		case "jmp":
			word |= immediate(line[1], pc, 12)
		case "li":
			word |= register(line[1])<<9 | immediate(line[2], pc, 9)
		case "add", "sub", "and", "or", "slt":
			word |= register(line[1])<<9 | register(line[2])<<6 | register(line[3])<<3
		default:
			word |= register(line[1])<<9 | register(line[2])<<6 | immediate(line[3], pc, 6)
		}
		words[pc] = word
	}
	return words
}
