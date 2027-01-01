package sequences

// PairWithSum returns the outermost pair of indexes whose values sum to the target.
func PairWithSum(sorted []int, target int) (i, j int, found bool) {
	i, j = 0, len(sorted)-1
	for i < j {
		switch sum := sorted[i] + sorted[j]; {
		case sum == target:
			return i, j, true
		case sum < target:
			i++
		default:
			j--
		}
	}
	return 0, 0, false
}

// LongestUniqueRun is the length, in runes, of the longest substring with no repeated character.
func LongestUniqueRun(text string) int {
	next := map[rune]int{} // for each rune, the position after the last time it was seen
	best, start, i := 0, 0, 0
	for _, char := range text {
		start = max(start, next[char])
		i++
		next[char] = i
		best = max(best, i-start)
	}
	return best
}

// NextGreater returns, for every index, the first greater value to its right, or -1.
func NextGreater(values []int) []int {
	answer := make([]int, len(values))
	var waiting []int // indexes; their values decrease from bottom to top
	for i, value := range values {
		answer[i] = -1
		for len(waiting) > 0 && values[waiting[len(waiting)-1]] < value {
			answer[waiting[len(waiting)-1]] = value
			waiting = waiting[:len(waiting)-1]
		}
		waiting = append(waiting, i)
	}
	return answer
}

// Balanced tells whether the brackets are balanced and properly nested.
func Balanced(text string) bool {
	var expected []rune
	for _, char := range text {
		switch char {
		case '(':
			expected = append(expected, ')')
		case '[':
			expected = append(expected, ']')
		case '{':
			expected = append(expected, '}')
		case ')', ']', '}':
			last := len(expected) - 1
			if last < 0 || expected[last] != char {
				return false
			}
			expected = expected[:last]
		}
	}
	return len(expected) == 0
}

// CountSubarraysWithSum counts the contiguous, non-empty subarrays that sum to exactly k.
func CountSubarraysWithSum(values []int, k int) int {
	seen := map[int]int{0: 1}
	prefix, count := 0, 0
	for _, value := range values {
		prefix += value
		count += seen[prefix-k]
		seen[prefix]++
	}
	return count
}

// ShortestWindowWithSum is the length of the shortest subarray with a sum of at least atLeast,
// or 0.
func ShortestWindowWithSum(positives []int, atLeast int) int {
	best, sum, left := 0, 0, 0
	for right, value := range positives {
		sum += value
		for sum >= atLeast && left <= right {
			if length := right - left + 1; best == 0 || length < best {
				best = length
			}
			sum -= positives[left]
			left++
		}
	}
	return best
}
