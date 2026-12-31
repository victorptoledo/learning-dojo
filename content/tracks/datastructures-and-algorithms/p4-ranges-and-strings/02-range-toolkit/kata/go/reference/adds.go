package ranges

import (
	"fmt"
)

// ApplyAdds returns n zeros after adding the delta of each update to the positions of [Lo, Hi).
func ApplyAdds(n int, updates []Update) []int {
	differences := make([]int, n+1)
	for _, u := range updates {
		checkRange(u.Lo, u.Hi, n)
		differences[u.Lo] += u.Delta
		differences[u.Hi] -= u.Delta
	}
	values := differences[:n]
	for i := 1; i < n; i++ {
		values[i] += values[i-1]
	}
	return values
}

func checkIndex(index, n int) {
	if index < 0 || index >= n {
		panic(fmt.Sprintf("ranges: no position %d in %d values", index, n))
	}
}

func checkRange(lo, hi, n int) {
	if lo < 0 || lo > hi || hi > n {
		panic(fmt.Sprintf("ranges: bad range [%d, %d) of %d values", lo, hi, n))
	}
}

func checkNotEmpty(lo, hi int) {
	if lo == hi {
		panic(fmt.Sprintf("ranges: the range [%d, %d) is empty", lo, hi))
	}
}
