package search

import (
	"errors"
	"fmt"
	"math/rand"
	"slices"
)

// LowerBound is the first index whose value is at least the target.
func LowerBound(sorted []int, target int) int {
	lo, hi := 0, len(sorted) // the answer is in [lo, hi]
	for lo < hi {
		mid := (lo + hi) / 2
		if sorted[mid] < target {
			lo = mid + 1
		} else {
			hi = mid
		}
	}
	return lo
}

// SearchRotated is the index of the target in a rotated ascending slice, or -1.
func SearchRotated(rotated []int, target int) int {
	lo, hi := 0, len(rotated)-1
	for lo <= hi {
		mid := (lo + hi) / 2
		if rotated[mid] == target {
			return mid
		}
		inLeft := rotated[lo] <= target && target < rotated[mid]
		if rotated[lo] > rotated[mid] { // the right half is the sorted one
			inLeft = target <= rotated[mid] || target > rotated[hi]
		}
		if inLeft {
			hi = mid - 1
		} else {
			lo = mid + 1
		}
	}
	return -1
}

// MinShipCapacity is the smallest capacity that ships everything, in order, within the days.
func MinShipCapacity(weights []int, days int) (int, error) {
	if days < 1 {
		return 0, errors.New("at least one day is needed")
	}
	lo, hi := 0, 0
	for _, weight := range weights {
		lo = max(lo, weight)
		hi += weight
	}
	for lo < hi {
		mid := (lo + hi) / 2
		if daysNeeded(weights, mid) <= days {
			hi = mid
		} else {
			lo = mid + 1
		}
	}
	return lo, nil
}

// KthSmallest is the k-th smallest value, with k from 1.
func KthSmallest(values []int, k int) (int, error) {
	if k < 1 || k > len(values) {
		return 0, fmt.Errorf("k is not in 1..%d: %d", len(values), k)
	}
	part := slices.Clone(values)
	for {
		pivot := part[rand.Intn(len(part))]
		// three-way partition: [0, less) < pivot, [less, greater) == pivot, [greater, ..) > pivot
		less, i, greater := 0, 0, len(part)
		for i < greater {
			switch {
			case part[i] < pivot:
				part[less], part[i] = part[i], part[less]
				less++
				i++
			case part[i] > pivot:
				greater--
				part[greater], part[i] = part[i], part[greater]
			default:
				i++
			}
		}
		switch {
		case k <= less:
			part = part[:less]
		case k > greater:
			part = part[greater:]
			k -= greater
		default:
			return pivot, nil
		}
	}
}

// CountInversions is the number of pairs in the wrong order.
func CountInversions(values []int) int {
	return sortAndCount(slices.Clone(values), make([]int, len(values)))
}

// CombinationSum returns every combination of candidates, with repetition, that sums to the
// target.
func CombinationSum(candidates []int, target int) [][]int {
	sorted := slices.Sorted(slices.Values(candidates))
	var found [][]int
	var chosen []int
	var backtrack func(start, left int)
	backtrack = func(start, left int) {
		if left == 0 {
			found = append(found, slices.Clone(chosen)) // chosen will change: keep a copy
			return
		}
		for i := start; i < len(sorted) && sorted[i] <= left; i++ {
			chosen = append(chosen, sorted[i])
			backtrack(i, left-sorted[i])    // i, not i + 1: a value can be used again
			chosen = chosen[:len(chosen)-1] // undo the choice
		}
	}
	backtrack(0, target)
	return found
}

func daysNeeded(weights []int, capacity int) int {
	days, load := 1, 0
	for _, weight := range weights {
		if load+weight > capacity {
			days++
			load = 0
		}
		load += weight
	}
	return days
}

func sortAndCount(values, buffer []int) int {
	if len(values) < 2 {
		return 0
	}
	mid := len(values) / 2
	left, right := values[:mid], values[mid:]
	count := sortAndCount(left, buffer[:mid]) + sortAndCount(right, buffer[mid:])
	i, j := 0, 0
	for k := range buffer {
		if j == len(right) || i < len(left) && left[i] <= right[j] {
			buffer[k] = left[i]
			i++
		} else {
			count += len(left) - i // it jumps over everything left in the left half
			buffer[k] = right[j]
			j++
		}
	}
	copy(values, buffer)
	return count
}
