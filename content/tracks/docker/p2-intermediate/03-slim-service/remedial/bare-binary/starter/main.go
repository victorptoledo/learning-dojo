// Command roman prints a number from 1 to 3999 in Roman numerals.
package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

var steps = []struct {
	value  int
	letter string
}{
	{1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"}, {100, "C"}, {90, "XC"},
	{50, "L"}, {40, "XL"}, {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"},
}

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: roman NUMBER")
		os.Exit(2)
	}
	number, err := strconv.Atoi(os.Args[1])
	if err != nil || number < 1 || number > 3999 {
		fmt.Fprintln(os.Stderr, "roman: want a number from 1 to 3999")
		os.Exit(1)
	}
	var out strings.Builder
	for _, step := range steps {
		for number >= step.value {
			out.WriteString(step.letter)
			number -= step.value
		}
	}
	fmt.Println(out.String())
}
