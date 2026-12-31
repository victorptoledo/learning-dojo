package routes

import (
	"cmp"
	"container/heap"
	"fmt"
	"slices"
	"strings"
)

// GridDistance is the fewest steps from S to E, or -1.
func GridDistance(grid []string) (int, error) {
	type cell struct{ row, column int }
	find := func(wanted byte) (cell, error) {
		for row, line := range grid {
			if column := strings.IndexByte(line, wanted); column >= 0 {
				return cell{row, column}, nil
			}
		}
		return cell{}, fmt.Errorf("the grid needs an %c", wanted)
	}
	start, err := find('S')
	if err != nil {
		return 0, err
	}
	end, err := find('E')
	if err != nil {
		return 0, err
	}
	width := len(grid[0])
	seen := make([]bool, len(grid)*width)
	seen[start.row*width+start.column] = true
	level := []cell{start}
	for steps := 0; len(level) > 0; steps++ {
		var next []cell
		for _, c := range level {
			if c == end {
				return steps, nil
			}
			for _, n := range [...]cell{{c.row + 1, c.column}, {c.row - 1, c.column}, {c.row, c.column + 1}, {c.row, c.column - 1}} {
				if n.row < 0 || n.row >= len(grid) || n.column < 0 || n.column >= width {
					continue
				}
				if at := n.row*width + n.column; !seen[at] && grid[n.row][n.column] != '#' {
					seen[at] = true
					next = append(next, n)
				}
			}
		}
		level = next
	}
	return -1, nil
}

// ShortestDistances returns the length of the shortest path from the source to every node, or -1.
func ShortestDistances(n int, edges []Edge, source int) ([]int, error) {
	distance, _, err := dijkstra(n, edges, source)
	return distance, err
}

// ShortestPath returns the nodes of one shortest path, or nothing when there is none.
func ShortestPath(n int, edges []Edge, source, target int) ([]int, error) {
	distance, previous, err := dijkstra(n, edges, source)
	if err != nil || distance[target] < 0 {
		return nil, err
	}
	path := []int{target}
	for node := target; node != source; {
		node = previous[node]
		path = append(path, node)
	}
	slices.Reverse(path)
	return path, nil
}

// MinimumSpanningTree is the total weight of a minimum spanning tree, or -1.
func MinimumSpanningTree(n int, edges []Edge) (int, error) {
	if err := checkWeights(edges); err != nil {
		return 0, err
	}
	byWeight := slices.SortedFunc(slices.Values(edges), func(a, b Edge) int { return cmp.Compare(a.Weight, b.Weight) })
	sets := NewUnionFind(n)
	total := 0
	for _, edge := range byWeight {
		if sets.Union(edge.From, edge.To) {
			total += edge.Weight
		}
	}
	if sets.Components() > 1 {
		return -1, nil
	}
	return total, nil
}

func checkWeights(edges []Edge) error {
	for _, edge := range edges {
		if edge.Weight < 0 {
			return fmt.Errorf("negative weight in %+v", edge)
		}
	}
	return nil
}

// dijkstra returns the distances from the source and the node before each one on its path.
func dijkstra(n int, edges []Edge, source int) (distance, previous []int, err error) {
	if err := checkWeights(edges); err != nil {
		return nil, nil, err
	}
	graph := make([][]Edge, n)
	for _, edge := range edges {
		graph[edge.From] = append(graph[edge.From], edge)
	}
	distance, previous = make([]int, n), make([]int, n)
	for i := range distance {
		distance[i] = -1
	}
	distance[source] = 0
	queue := &entryHeap{{0, source}}
	for queue.Len() > 0 {
		nearest := heap.Pop(queue).(entry)
		if nearest.distance > distance[nearest.node] {
			continue // an outdated entry: a shorter path was found
		}
		for _, edge := range graph[nearest.node] {
			candidate := nearest.distance + edge.Weight
			if distance[edge.To] < 0 || candidate < distance[edge.To] {
				distance[edge.To], previous[edge.To] = candidate, nearest.node
				heap.Push(queue, entry{candidate, edge.To})
			}
		}
	}
	return distance, previous, nil
}

type entry struct{ distance, node int }

// entryHeap is a heap.Interface with the shortest distance first.
type entryHeap []entry

func (h entryHeap) Len() int           { return len(h) }
func (h entryHeap) Less(i, j int) bool { return h[i].distance < h[j].distance }
func (h entryHeap) Swap(i, j int)      { h[i], h[j] = h[j], h[i] }
func (h *entryHeap) Push(e any)        { *h = append(*h, e.(entry)) }

func (h *entryHeap) Pop() any {
	last := (*h)[len(*h)-1]
	*h = (*h)[:len(*h)-1]
	return last
}
