package script_test

import (
	"errors"
	"fmt"
	"math"
	"math/rand"
	"slices"
	"strconv"
	"strings"
	"testing"
	"time"

	"dojo/script"
)

const maxSteps = 100_000_000

var opsByName = map[string]script.Op{}

func init() {
	for op := script.Push; op <= script.JumpIfZero; op++ {
		opsByName[op.String()] = op
	}
}

// assemble makes bytecode from a text such as "Push 1, Print".
func assemble(text string) []script.Instr {
	var code []script.Instr
	for part := range strings.SplitSeq(text, ",") {
		name, arg, hasArg := strings.Cut(strings.TrimSpace(part), " ")
		if name == "" {
			continue
		}
		op, known := opsByName[name]
		if !known {
			panic("unknown operation " + name)
		}
		instr := script.Instr{Op: op}
		if hasArg {
			n, err := strconv.ParseInt(arg, 10, 64)
			if err != nil {
				panic(err)
			}
			instr.Arg = n
		}
		code = append(code, instr)
	}
	return code
}

func run(source string) ([]int64, error) {
	code, err := script.Compile(source)
	if err != nil {
		return nil, err
	}
	return script.Run(code, maxSteps)
}

func checkOutput(t *testing.T, source string, want ...int64) {
	t.Helper()
	if got, err := run(source); err != nil || !slices.Equal(got, want) {
		t.Errorf("%s\nprinted %v, error %v; want %v", source, got, err, want)
	}
}

// ---- bytecode -----------------------------------------------------------------------------

func checkCode(t *testing.T, source, want string) {
	t.Helper()
	if got, err := script.Compile(source); err != nil || !slices.Equal(got, assemble(want)) {
		t.Errorf("Compile(%q)\ngot  %v, error %v\nwant %v", source, got, err, assemble(want))
	}
}

func TestExpressionsCompileInPostOrder(t *testing.T) {
	checkCode(t, "print 7 - 2 - 1", "Push 7, Push 2, Sub, Push 1, Sub, Print")
	checkCode(t, "print (1 + 2) * 3", "Push 1, Push 2, Add, Push 3, Mul, Print")
	checkCode(t, "print --4 % 3", "Push 4, Neg, Neg, Push 3, Mod, Print")
	checkCode(t, "print 1 + 2 <= 3 * 4", "Push 1, Push 2, Add, Push 3, Push 4, Mul, Le, Print")
	checkCode(t, "print 9223372036854775807", "Push 9223372036854775807, Print")
}

func TestVariablesGetSlotsInDeclarationOrder(t *testing.T) {
	checkCode(t, "let x = 5; let y = 6\nx = y - x; print x",
		"Push 5, Store 0, Push 6, Store 1, Load 1, Load 0, Sub, Store 0, Load 0, Print")
}

func TestComparisonsCompileToOneInstructionEach(t *testing.T) {
	for symbol, op := range map[string]string{"<": "Lt", "<=": "Le", ">": "Gt", ">=": "Ge", "==": "Eq", "!=": "Ne"} {
		checkCode(t, "print 1 "+symbol+" 2", "Push 1, Push 2, "+op+", Print")
	}
}

func TestWhileAndIfCompileToJumps(t *testing.T) {
	checkCode(t, "let i = 0\nwhile i < 3 {\n  print i\n  i = i + 1\n}\n",
		"Push 0, Store 0, Load 0, Push 3, Lt, JumpIfZero 13, Load 0, Print, Load 0, Push 1, Add, Store 0, Jump 2")
	checkCode(t, "if 1 { print 10 } else { print 20 }",
		"Push 1, JumpIfZero 5, Push 10, Print, Jump 7, Push 20, Print")
	checkCode(t, "if 0 { print 10 }\nprint 30", "Push 0, JumpIfZero 4, Push 10, Print, Push 30, Print")
}

func TestEmptyProgramsAndCommentsCompileToNothing(t *testing.T) {
	checkCode(t, "", "")
	checkCode(t, "\n\n  # just a comment\n;;\n", "")
	checkCode(t, "print 1 # one\n", "Push 1, Print")
}

// ---- running ------------------------------------------------------------------------------

func TestArithmetic(t *testing.T) {
	checkOutput(t, "print -7 / 2; print -7 % 2; print 7 / 2; print 7 % -2; print 7 / -2", -3, -1, 3, 1, -3)
	checkOutput(t, "print 2000000000 * 2; print 9223372036854775807 + 1; print -9223372036854775807 - 2",
		4_000_000_000, math.MinInt64, math.MaxInt64)
	checkOutput(t, "let min = -9223372036854775807 - 1; print -min; print min / -1; print min % -1; print min * -1",
		math.MinInt64, math.MinInt64, 0, math.MinInt64)
}

func TestComparisonsProduceOneOrZero(t *testing.T) {
	checkOutput(t, "print 1 < 2; print 2 < 1; print 2 <= 2; print 3 > 2; print 3 >= 4; print 5 == 5; print 5 != 6",
		1, 0, 1, 1, 0, 1, 1)
}

func TestElseIfChains(t *testing.T) {
	checkOutput(t, `
		let n = 0
		while n < 4 {
			if n == 0 { print 100 } else if n == 1 { print 200 } else { print n }
			n = n + 1
		}
	`, 100, 200, 2, 3)
}

func TestFibonacci(t *testing.T) {
	// the let inside the loop body is compiled once, so it is fine to run it many times
	checkOutput(t, `
		let a = 0
		let b = 1
		let n = 0
		while n < 10 {
			print a
			let t = 0
			t = a + b; a = b; b = t
			n = n + 1
		}
	`, 0, 1, 1, 2, 3, 5, 8, 13, 21, 34)
}

func TestEuclidAndNestedLoops(t *testing.T) {
	checkOutput(t, `
		let a = 1071
		let b = 462
		while b != 0 { let t = b; b = a % b; a = t }
		print a
	`, 21)
	checkOutput(t, `
		let n = 2
		while n < 30 {
			let d = 2
			let prime = 1
			while d * d <= n {
				if n % d == 0 { prime = 0 }
				d = d + 1
			}
			if prime { print n }
			n = n + 1
		}
	`, 2, 3, 5, 7, 11, 13, 17, 19, 23, 29)
}

// ---- errors -------------------------------------------------------------------------------

func TestCompileErrorsReportTheLine(t *testing.T) {
	for source, line := range map[string]int{
		"print x":                            1,
		"let a = 1\nprint a + b":             2,
		"let a = 1\n\nlet a = 2":             3,
		"let x = x + 1":                      1,
		"y = 3":                              1,
		"print (1 + 2":                       1,
		"print 1 +\nprint 2":                 1,
		"while 1 { print 1":                  1,
		"if 1 { print 1 }\nelse { print 2 }": 2,
		"print 1 2":                          1,
		"let = 4":                            1,
		"print 1 < 2 < 3":                    1,
		"\n\nprint 1 & 2":                    3,
		"print 9223372036854775808":          1,
		"let print = 1":                      1,
		"}":                                  1,
	} {
		code, err := script.Compile(source)
		var compileError *script.CompileError
		if !errors.As(err, &compileError) || compileError.Line != line {
			t.Errorf("Compile(%q) = %v, error %v; want a *CompileError at line %d", source, code, err, line)
		}
	}
}

func checkFails(t *testing.T, what string, code []script.Instr, maxSteps int) {
	t.Helper()
	if got, err := script.Run(code, maxSteps); !errors.Is(err, script.ErrVM) {
		t.Errorf("%s: printed %v, error %v; want an error that wraps ErrVM", what, got, err)
	}
}

func TestDivisionByZeroIsAVMError(t *testing.T) {
	for _, source := range []string{"let z = 0\nprint 1 / z", "print 5 % (2 - 2)"} {
		code, err := script.Compile(source)
		if err != nil {
			t.Fatal(err)
		}
		checkFails(t, source, code, maxSteps)
	}
}

func TestEndlessLoopsHitTheStepLimit(t *testing.T) {
	code, err := script.Compile("while 1 { }")
	if err != nil {
		t.Fatal(err)
	}
	checkFails(t, "while 1 { }", code, 1_000)
	checkFails(t, "2 instructions with a limit of 1", assemble("Push 1, Print"), 1)
	if got, err := script.Run(assemble("Push 1, Print"), 2); err != nil || !slices.Equal(got, []int64{1}) {
		t.Errorf("2 instructions with a limit of 2: printed %v, error %v; want [1]", got, err)
	}
}

func TestTheMachineRejectsBrokenBytecode(t *testing.T) {
	for _, broken := range []string{"Add", "Push 1, Add", "Print", "Store 0", "Neg", "Jump 5", "Push 0, JumpIfZero -1"} {
		checkFails(t, broken, assemble(broken), maxSteps)
	}
}

func TestHandwrittenBytecodeRuns(t *testing.T) {
	countdown := "Push 3, Store 0, Load 0, JumpIfZero 11, Load 0, Print, Load 0, Push 1, Sub, Store 0, Jump 2"
	for source, want := range map[string][]int64{"Jump 1": nil, countdown: {3, 2, 1}} {
		if got, err := script.Run(assemble(source), maxSteps); err != nil || !slices.Equal(got, want) {
			t.Errorf("%s: printed %v, error %v; want %v", source, got, err, want)
		}
	}
}

// randomExpression returns the text of a random expression and its value.
func randomExpression(random *rand.Rand, depth int) (string, int64) {
	if depth == 0 || random.Intn(4) == 0 {
		n := random.Int63n(50)
		return fmt.Sprint(n), n
	}
	kind := random.Intn(5)
	left, a := randomExpression(random, depth-1)
	if kind == 0 {
		return "-(" + left + ")", -a
	}
	right, b := randomExpression(random, depth-1)
	switch kind {
	case 1:
		return "(" + left + " + " + right + ")", a + b
	case 2:
		return "(" + left + " - " + right + ")", a - b
	case 3:
		return "(" + left + " * " + right + ")", a * b
	}
	if a < b {
		return "(" + left + " < " + right + ")", 1
	}
	return "(" + left + " < " + right + ")", 0
}

func TestRandomExpressionsMatchGo(t *testing.T) {
	random := rand.New(rand.NewSource(64))
	for range 500 {
		text, value := randomExpression(random, 4)
		checkOutput(t, "print "+text, value)
	}
}

func TestALongLoopRunsQuickly(t *testing.T) {
	var want int64
	for k := range int64(1_000_000) {
		want += k % 7
	}
	started := time.Now()
	checkOutput(t, `
		let i = 0
		let sum = 0
		while i < 1000000 { sum = sum + i % 7; i = i + 1 }
		print sum
	`, want)
	if elapsed := time.Since(started); elapsed > 10*time.Second {
		t.Errorf("too slow: %v", elapsed)
	}
}
