package script

import "fmt"

// Run runs bytecode and returns what it printed. It stops with an error after maxSteps
// instructions.
func Run(code []Instr, maxSteps int) ([]int64, error) {
	var stack, output []int64
	slots := map[int64]int64{}
	pop := func() int64 {
		top := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		return top
	}
	pc := 0
	for steps := 0; pc != len(code); steps++ {
		if pc < 0 || pc > len(code) {
			return nil, fmt.Errorf("%w: jump outside the code, to %d", ErrVM, pc)
		}
		if steps == maxSteps {
			return nil, fmt.Errorf("%w: no end after %d instructions", ErrVM, maxSteps)
		}
		i := code[pc]
		if len(stack) < pops(i.Op) {
			return nil, fmt.Errorf("%w: not enough values on the stack for %v at %d", ErrVM, i, pc)
		}
		pc++
		switch i.Op {
		case Push:
			stack = append(stack, i.Arg)
		case Load:
			stack = append(stack, slots[i.Arg])
		case Store:
			slots[i.Arg] = pop()
		case Neg:
			stack = append(stack, -pop())
		case Print:
			output = append(output, pop())
		case Jump:
			pc = int(i.Arg)
		case JumpIfZero:
			if pop() == 0 {
				pc = int(i.Arg)
			}
		default:
			b, a := pop(), pop()
			if b == 0 && (i.Op == Div || i.Op == Mod) {
				return nil, fmt.Errorf("%w: division by zero at %d", ErrVM, pc-1)
			}
			stack = append(stack, calculate(i.Op, a, b))
		}
	}
	return output, nil
}

// pops is how many values an operation takes from the stack.
func pops(op Op) int {
	switch op {
	case Push, Load, Jump:
		return 0
	case Store, Neg, Print, JumpIfZero:
		return 1
	}
	return 2
}

func calculate(op Op, a, b int64) int64 {
	switch op {
	case Add:
		return a + b
	case Sub:
		return a - b
	case Mul:
		return a * b
	case Div:
		return a / b
	case Mod:
		return a % b
	case Lt:
		return toInt(a < b)
	case Le:
		return toInt(a <= b)
	case Gt:
		return toInt(a > b)
	case Ge:
		return toInt(a >= b)
	case Eq:
		return toInt(a == b)
	default:
		return toInt(a != b)
	}
}

func toInt(condition bool) int64 {
	if condition {
		return 1
	}
	return 0
}
