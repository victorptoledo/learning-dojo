package routes_test

import (
	"fmt"
	"math/rand"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/routes"
)

const limit = 5 * time.Second

func randomEdges(random *rand.Rand, n, count, maxWeight int) []routes.Edge {
	edges := make([]routes.Edge, count)
	for i := range edges {
		edges[i] = routes.Edge{From: random.Intn(n), To: random.Intn(n), Weight: random.Intn(maxWeight + 1)}
	}
	return edges
}

// ---- union-find ----

func TestUnionFindMatchesNaiveLabels(t *testing.T) {
	const n = 60
	random := rand.New(rand.NewSource(41))
	sets := routes.NewUnionFind(n)
	label := make([]int, n)
	for i := range label {
		label[i] = i
	}
	for range 2_000 {
		a, b, c, d := random.Intn(n), random.Intn(n), random.Intn(n), random.Intn(n)
		check(t, "Union", sets.Union(a, b), label[a] != label[b])
		size, distinct, from, to := 0, map[int]bool{}, label[b], label[a]
		for i := range label {
			if label[i] == from {
				label[i] = to
			}
		}
		for _, name := range label {
			distinct[name] = true
			if name == label[c] {
				size++
			}
		}
		check(t, "Connected", sets.Connected(c, d), label[c] == label[d])
		check(t, "Size", sets.Size(c), size)
		check(t, "Components", sets.Components(), len(distinct))
	}
}

func TestAnElementOutsidePanics(t *testing.T) {
	for _, outside := range []int{4, -1} {
		func() {
			defer func() {
				if recover() == nil {
					t.Errorf("Find(%d) of 4 elements did not panic", outside)
				}
			}()
			routes.NewUnionFind(4).Find(outside)
		}()
	}
}

func TestUnionFindStaysFastOnAChain(t *testing.T) {
	const n = 1_000_000
	within(t, limit, func() {
		sets := routes.NewUnionFind(n)
		for i := range n - 1 {
			sets.Union(i, i+1)
		}
		check(t, "Components", sets.Components(), 1)
		check(t, "Size", sets.Size(0), n)
		for i := range n {
			if !sets.Connected(0, i) {
				t.Fatalf("%d is not connected", i)
			}
		}
	})
}

// ---- grid ----

func TestGridDistances(t *testing.T) {
	for _, c := range []struct {
		grid []string
		want int
	}{
		{[]string{"SE"}, 1},
		{[]string{"S#E"}, -1},
		{[]string{"S..", "##.", "E.."}, 6},
		{[]string{"#S.", "...", "E.#"}, 3},
	} {
		check(t, fmt.Sprintf("GridDistance(%q)", c.grid), must(routes.GridDistance(c.grid)), c.want)
	}
	for _, bad := range [][]string{{"S.."}, {"..E"}, nil} {
		if got, err := routes.GridDistance(bad); err == nil {
			t.Errorf("GridDistance(%q) = %d, want an error", bad, got)
		}
	}
}

func TestALargeMazeIsOneBFS(t *testing.T) {
	const size = 2_000
	open, wall := strings.Repeat(".", size), strings.Repeat("#", size-1)
	rows := slices.Repeat([]string{open, wall + ".", open, "." + wall}, size/4)
	rows[0] = "S" + open[1:]
	rows[size-2] = open[1:] + "E" // the end of a long snake
	within(t, limit, func() {
		check(t, "GridDistance", must(routes.GridDistance(rows)), size*(size-1)/2-1)
	})
}

// ---- shortest paths ----

// bellmanFord is slow and simple.
func bellmanFord(n int, edges []routes.Edge, source int) []int {
	const far = 1_000_000
	distance := slices.Repeat([]int{far}, n)
	distance[source] = 0
	for range n {
		for _, e := range edges {
			distance[e.To] = min(distance[e.To], distance[e.From]+e.Weight)
		}
	}
	for i, d := range distance {
		if d >= far {
			distance[i] = -1
		}
	}
	return distance
}

// cost is the cheapest way along the path; it is -1 when a step has no edge.
func cost(edges []routes.Edge, path []int) int {
	total := 0
	for i, to := range path[1:] {
		best := -1
		for _, e := range edges {
			if e.From == path[i] && e.To == to && (best < 0 || e.Weight < best) {
				best = e.Weight
			}
		}
		if best < 0 {
			return -1
		}
		total += best
	}
	return total
}

func TestDistancesAndPathsMatchBellmanFord(t *testing.T) {
	random := rand.New(rand.NewSource(42))
	for range 300 {
		n := 1 + random.Intn(9)
		edges := randomEdges(random, n, random.Intn(20), 9)
		source, target := random.Intn(n), random.Intn(n)
		want := bellmanFord(n, edges, source)
		if got := must(routes.ShortestDistances(n, edges, source)); !slices.Equal(got, want) {
			t.Fatalf("ShortestDistances(%d, %v, %d) = %v, want %v", n, edges, source, got, want)
		}
		path := must(routes.ShortestPath(n, edges, source, target))
		if want[target] < 0 {
			check(t, "the length of a path that does not exist", len(path), 0)
		} else if len(path) == 0 || path[0] != source || path[len(path)-1] != target || cost(edges, path) != want[target] {
			t.Fatalf("ShortestPath(%d, %v, %d, %d) = %v, want a path of length %d", n, edges, source, target, path, want[target])
		}
	}
	check(t, "a path to itself", must(routes.ShortestPath(5, nil, 3, 3)), []int{3})
	if got, err := routes.ShortestDistances(2, []routes.Edge{{0, 1, -1}}, 0); err == nil {
		t.Errorf("ShortestDistances with a negative weight = %v, want an error", got)
	}
}

func TestDijkstraHandlesALargeGraph(t *testing.T) {
	const n = 200_000
	edges := randomEdges(rand.New(rand.NewSource(43)), n, 800_000, 100_000)
	for i := range n - 1 {
		edges = append(edges, routes.Edge{From: i, To: i + 1, Weight: 1_000}) // a slow road through everything
	}
	within(t, limit, func() {
		distances := must(routes.ShortestDistances(n, edges, 0))
		for i, d := range distances {
			if d < 0 || i > 0 && d > distances[i-1]+1_000 {
				t.Fatalf("the distance to %d is %d", i, d)
			}
		}
	})
	within(t, limit, func() {
		path := must(routes.ShortestPath(n, edges, 0, n-1))
		check(t, "the ends of the path", []int{path[0], path[len(path)-1]}, []int{0, n - 1})
	})
}

// ---- spanning trees ----

// prim is O(n × edges), fine for small graphs.
func prim(n int, edges []routes.Edge) int {
	reached, total := map[int]bool{0: true}, 0
	for len(reached) < n {
		best := routes.Edge{Weight: -1}
		for _, e := range edges {
			if reached[e.From] != reached[e.To] && (best.Weight < 0 || e.Weight < best.Weight) {
				best = e
			}
		}
		if best.Weight < 0 {
			return -1
		}
		reached[best.From], reached[best.To] = true, true
		total += best.Weight
	}
	return total
}

func TestSpanningTreesMatchPrim(t *testing.T) {
	random := rand.New(rand.NewSource(44))
	for range 300 {
		n := 1 + random.Intn(9)
		edges := randomEdges(random, n, random.Intn(25), 20)
		before := slices.Clone(edges)
		check(t, fmt.Sprintf("MinimumSpanningTree(%d, %v)", n, before), must(routes.MinimumSpanningTree(n, edges)), prim(n, before))
		if !slices.Equal(edges, before) {
			t.Fatal("the edges must not change")
		}
	}
	check(t, "MinimumSpanningTree(0, nil)", must(routes.MinimumSpanningTree(0, nil)), 0)
	check(t, "MinimumSpanningTree(2, nil)", must(routes.MinimumSpanningTree(2, nil)), -1)
	if got, err := routes.MinimumSpanningTree(2, []routes.Edge{{0, 1, -1}}); err == nil {
		t.Errorf("MinimumSpanningTree with a negative weight = %d, want an error", got)
	}
}

func TestKruskalHandlesALargeGraph(t *testing.T) {
	const n = 200_000
	random := rand.New(rand.NewSource(45))
	edges := randomEdges(random, n, 800_000, 999_999)
	for i := 1; i < n; i++ {
		edges = append(edges, routes.Edge{From: i, To: random.Intn(i), Weight: 1_000_000})
	}
	within(t, limit, func() {
		if total := must(routes.MinimumSpanningTree(n, edges)); total <= 0 || total >= 1_000_000*(n-1) {
			t.Errorf("the total is %d", total)
		}
	})
}
