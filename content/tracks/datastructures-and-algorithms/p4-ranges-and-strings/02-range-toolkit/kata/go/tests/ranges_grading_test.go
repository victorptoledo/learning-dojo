package ranges_test

import (
	"fmt"
	"math/rand"
	"slices"
	"testing"
	"time"

	"dojo/ranges"
)

const limit = 5 * time.Second

func numbers(random *rand.Rand, length, low, high int) []int {
	values := make([]int, length)
	for i := range values {
		values[i] = low + random.Intn(high-low+1)
	}
	return values
}

func randomRange(random *rand.Rand, n, least int) (lo, hi int) {
	lo = random.Intn(n - least + 1)
	return lo, lo + least + random.Intn(n-lo-least+1)
}

func total(values []int) int {
	sum := 0
	for _, value := range values {
		sum += value
	}
	return sum
}

func panics(t *testing.T, call string, f func()) {
	t.Helper()
	defer func() {
		if recover() == nil {
			t.Errorf("%s did not panic", call)
		}
	}()
	f()
}

// ---- correctness against loops ----

func TestRangeAddsMatchALoop(t *testing.T) {
	random := rand.New(rand.NewSource(1))
	for range 200 {
		n := random.Intn(12)
		want, updates := make([]int, n), make([]ranges.Update, random.Intn(8))
		for i := range updates {
			lo, hi := randomRange(random, n, 0)
			updates[i] = ranges.Update{Lo: lo, Hi: hi, Delta: random.Intn(21) - 10}
			for p := lo; p < hi; p++ {
				want[p] += updates[i].Delta
			}
		}
		if got := ranges.ApplyAdds(n, updates); !slices.Equal(got, want) {
			t.Fatalf("ApplyAdds(%d, %v) = %v, want %v", n, updates, got, want)
		}
	}
	check(t, "the length of no positions", len(ranges.ApplyAdds(0, []ranges.Update{{0, 0, 7}})), 0)
}

func TestFenwickMatchesAPlainSlice(t *testing.T) {
	random := rand.New(rand.NewSource(2))
	for range 200 {
		n := random.Intn(20)
		plain := numbers(random, n, -9, 9)
		f := ranges.NewFenwick(plain)
		plain = slices.Clone(plain)
		check(t, "Len", f.Len(), n)
		for range 40 {
			if n > 0 && random.Intn(2) == 0 {
				i, value := random.Intn(n), random.Intn(19)-9
				if random.Intn(2) == 0 {
					f.Set(i, value)
					plain[i] = value
				} else {
					f.Add(i, value)
					plain[i] += value
				}
				check(t, "Get", f.Get(i), plain[i])
			}
			lo, hi := randomRange(random, n, 0)
			if got, want := f.Sum(lo, hi), total(plain[lo:hi]); got != want {
				t.Fatalf("Sum(%d, %d) of %v = %d, want %d", lo, hi, plain, got, want)
			}
		}
	}
}

func TestTheConstructorsCopyTheirSlice(t *testing.T) {
	values := []int{1, 2, 3}
	f, sparse, tree := ranges.NewFenwick(values), ranges.NewSparseMin(values), ranges.NewMaxTree(values)
	values[0], values[1] = 100, -100
	check(t, "Sum(0, 3)", f.Sum(0, 3), 6)
	check(t, "Get(0)", f.Get(0), 1)
	check(t, "FirstReaching(2)", f.FirstReaching(2), 1)
	check(t, "Min(0, 3)", sparse.Min(0, 3), 1)
	check(t, "Max(0, 3)", tree.Max(0, 3), 3)
}

func TestSearchByPrefixMatchesAScan(t *testing.T) {
	random := rand.New(rand.NewSource(3))
	for range 300 {
		plain := numbers(random, 1+random.Intn(40), 0, 5)
		f := ranges.NewFenwick(plain)
		for range 10 {
			i := random.Intn(len(plain))
			plain[i] = random.Intn(6)
			f.Set(i, plain[i])
			target, want := 1+random.Intn(total(plain)+3), -1
			for p := range plain {
				if total(plain[:p+1]) >= target {
					want = p
					break
				}
			}
			if got := f.FirstReaching(target); got != want {
				t.Fatalf("FirstReaching(%d) of %v = %d, want %d", target, plain, got, want)
			}
		}
	}
	check(t, "FirstReaching(1) of nothing", ranges.NewFenwick(nil).FirstReaching(1), -1)
	check(t, "FirstReaching(1) after zeros", ranges.NewFenwick([]int{0, 0, 0, 0, 0, 0, 1}).FirstReaching(1), 6)
}

func TestSearchByPrefixNeedsAPositiveTargetAndNoNegativeValues(t *testing.T) {
	f := ranges.NewFenwick([]int{2, -1, 4})
	panics(t, "FirstReaching with a negative value", func() { f.FirstReaching(1) })
	f.Set(1, 0)
	check(t, "FirstReaching(3)", f.FirstReaching(3), 2)
	panics(t, "FirstReaching(0)", func() { f.FirstReaching(0) })
	f.Add(2, -10)
	panics(t, "FirstReaching with a new negative value", func() { f.FirstReaching(1) })
	f.Add(2, 10)
	check(t, "FirstReaching(1)", f.FirstReaching(1), 0)
}

func TestSparseMinAndMaxTreeMatchLoops(t *testing.T) {
	random := rand.New(rand.NewSource(4))
	for range 200 {
		n := 1 + random.Intn(30)
		plain := numbers(random, n, -6, 6) // small values: many ties
		sparse, tree := ranges.NewSparseMin(plain), ranges.NewMaxTree(plain)
		for range 30 {
			lo, hi := randomRange(random, n, 1)
			if got, want := sparse.Min(lo, hi), slices.Min(plain[lo:hi]); got != want {
				t.Fatalf("Min(%d, %d) of %v = %d, want %d", lo, hi, plain, got, want)
			}
		}
		plain = slices.Clone(plain)
		for range 30 {
			if random.Intn(2) == 0 {
				i := random.Intn(n)
				plain[i] = random.Intn(13) - 6
				tree.Set(i, plain[i])
			}
			lo, hi := randomRange(random, n, 1)
			want := slices.Max(plain[lo:hi])
			at := lo + slices.Index(plain[lo:hi], want)
			if tree.Max(lo, hi) != want || tree.ArgMax(lo, hi) != at {
				t.Fatalf("the maximum of [%d, %d) of %v is %d at %d, want %d at %d", lo, hi, plain, tree.Max(lo, hi), tree.ArgMax(lo, hi), want, at)
			}
		}
	}
}

func TestBadRangesAndIndexesPanic(t *testing.T) {
	values := []int{4, 5, 6}
	f, sparse, tree := ranges.NewFenwick(values), ranges.NewSparseMin(values), ranges.NewMaxTree(values)
	for _, r := range [][2]int{{-1, 2}, {0, 4}, {2, 1}} {
		lo, hi := r[0], r[1]
		panics(t, fmt.Sprintf("Sum(%d, %d)", lo, hi), func() { f.Sum(lo, hi) })
		panics(t, fmt.Sprintf("Min(%d, %d)", lo, hi), func() { sparse.Min(lo, hi) })
		panics(t, fmt.Sprintf("ArgMax(%d, %d)", lo, hi), func() { tree.ArgMax(lo, hi) })
		panics(t, fmt.Sprintf("an update of [%d, %d)", lo, hi), func() { ranges.ApplyAdds(3, []ranges.Update{{lo, hi, 1}}) })
	}
	for _, outside := range []int{3, -1} {
		panics(t, fmt.Sprintf("Add at %d", outside), func() { f.Add(outside, 1) })
		panics(t, fmt.Sprintf("Set at %d", outside), func() { f.Set(outside, 1) })
		panics(t, fmt.Sprintf("Get at %d", outside), func() { f.Get(outside) })
		panics(t, fmt.Sprintf("Set of a MaxTree at %d", outside), func() { tree.Set(outside, 1) })
	}
	panics(t, "Min of an empty range", func() { sparse.Min(1, 1) })
	panics(t, "Max of an empty range", func() { tree.Max(2, 2) })
	panics(t, "ApplyAdds with n = -1", func() { ranges.ApplyAdds(-1, nil) })
	check(t, "Sum(1, 1)", f.Sum(1, 1), 0)
	check(t, "Sum(0, 3) after all the panics", f.Sum(0, 3), 15)
}

// ---- scale ----

func TestManyRangeAdds(t *testing.T) {
	const n = 300_000
	random := rand.New(rand.NewSource(5))
	updates := make([]ranges.Update, n)
	for i := range updates {
		updates[i] = ranges.Update{Lo: random.Intn(n / 10), Hi: n - random.Intn(n/10), Delta: 1}
	}
	within(t, limit, func() { check(t, "the middle", ranges.ApplyAdds(n, updates)[n/2], n) })
}

func TestFenwickWithAMillionValues(t *testing.T) {
	const n = 1_000_000
	random := rand.New(rand.NewSource(6))
	values := numbers(random, n, 0, 100)
	within(t, limit, func() {
		f := ranges.NewFenwick(values)
		for range 400_000 {
			f.Add(random.Intn(n), random.Intn(10))
			lo := random.Intn(n / 2)
			if f.Sum(lo, lo+n/2) <= 0 || f.FirstReaching(1+random.Intn(45_000_000)) < 0 { // the total is about 50 million
				t.Fatal("a wrong sum or position")
			}
		}
	})
}

func TestSparseMinWithHalfAMillionValues(t *testing.T) {
	const n = 500_000
	random := rand.New(rand.NewSource(7))
	values := numbers(random, n, -1_000_000, 1_000_000)
	within(t, limit, func() {
		sparse := ranges.NewSparseMin(values)
		for range 2_000_000 {
			lo := random.Intn(n / 2)
			if sparse.Min(lo, lo+1+random.Intn(n/2)) > values[lo] {
				t.Fatalf("a wrong minimum from %d", lo)
			}
		}
	})
}

func TestMaxTreeWithHalfAMillionValues(t *testing.T) {
	const n = 500_000
	random := rand.New(rand.NewSource(8))
	values := numbers(random, n, -1_000_000, 1_000_000)
	within(t, limit, func() {
		tree := ranges.NewMaxTree(values)
		for range 500_000 {
			tree.Set(random.Intn(n), random.Intn(2_000_000)-1_000_000)
			lo, length := random.Intn(n/2), 1+random.Intn(n/2)
			if at := tree.ArgMax(lo, lo+length); at < lo || at >= lo+length {
				t.Fatalf("%d is not in [%d, %d)", at, lo, lo+length)
			}
		}
	})
}
