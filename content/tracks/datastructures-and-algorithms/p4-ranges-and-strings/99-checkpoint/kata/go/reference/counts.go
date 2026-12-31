package logindex

// counts holds a number per line, with a Fenwick tree of sums and a segment tree of the largest.
type counts struct {
	values []int
	sums   []int // 1-based
	best   []int // positions, with the leaves at capacity + i
}

// newCounts builds both trees in O(capacity); the capacity is a power of two.
func newCounts(values []int, capacity int) *counts {
	c := &counts{make([]int, capacity), make([]int, capacity+1), make([]int, 2*capacity)}
	copy(c.values, values)
	for i := 1; i <= capacity; i++ {
		c.sums[i] += c.values[i-1]
		if parent := i + i&-i; parent <= capacity {
			c.sums[parent] += c.sums[i]
		}
		c.best[capacity+i-1] = i - 1
	}
	for i := capacity - 1; i > 0; i-- {
		c.best[i] = c.better(c.best[2*i], c.best[2*i+1])
	}
	return c
}

func (c *counts) set(line, value int) {
	delta := value - c.values[line]
	if delta == 0 {
		return
	}
	c.values[line] = value
	for i := line + 1; i < len(c.sums); i += i & -i {
		c.sums[i] += delta
	}
	for i := (line + len(c.values)) / 2; i > 0; i /= 2 {
		c.best[i] = c.better(c.best[2*i], c.best[2*i+1])
	}
}

// prefix is the sum of the first lines.
func (c *counts) prefix(lines int) int {
	sum := 0
	for i := lines; i > 0; i &= i - 1 {
		sum += c.sums[i]
	}
	return sum
}

// reaching is the first position whose running total reaches the target, or the capacity.
func (c *counts) reaching(target int) int {
	position := 0
	for step := len(c.values); step > 0; step /= 2 {
		if next := position + step; next < len(c.sums) && c.sums[next] < target {
			position = next
			target -= c.sums[next]
		}
	}
	return position
}

// argMax is the position of the largest number of [from, to), the first one on ties.
func (c *counts) argMax(from, to int) int {
	best := from
	low, high := from+len(c.values), to+len(c.values)
	for low < high {
		if low%2 == 1 {
			best = c.better(best, c.best[low])
			low++
		}
		if high%2 == 1 {
			high--
			best = c.better(best, c.best[high])
		}
		low, high = low/2, high/2
	}
	return best
}

func (c *counts) better(a, b int) int {
	if c.values[a] > c.values[b] || c.values[a] == c.values[b] && a < b {
		return a
	}
	return b
}
