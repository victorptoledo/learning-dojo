package script_test

import (
	"slices"
	"testing"

	"dojo/script"
)

func TestMultiplicationIsEmittedBeforeAddition(t *testing.T) {
	got, err := script.Compile("print 1 + 2 * 3")
	want := []script.Instr{{script.Push, 1}, {script.Push, 2}, {script.Push, 3}, {script.Mul, 0}, {script.Add, 0}, {script.Print, 0}}
	if err != nil || !slices.Equal(got, want) {
		t.Errorf("Compile = %v, %v; want %v", got, err, want)
	}
}

func TestALoopPrintsItsCounter(t *testing.T) {
	code, err := script.Compile(`
		let i = 0
		while i < 3 {
			print i
			i = i + 1
		}
	`)
	if err != nil {
		t.Fatal(err)
	}
	if got, err := script.Run(code, 1000); err != nil || !slices.Equal(got, []int64{0, 1, 2}) {
		t.Errorf("Run = %v, %v; want [0 1 2]", got, err)
	}
}
