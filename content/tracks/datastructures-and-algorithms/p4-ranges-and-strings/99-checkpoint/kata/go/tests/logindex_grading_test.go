package logindex_test

import (
	"fmt"
	"math/rand"
	"strings"
	"testing"
	"time"

	"dojo/logindex"
)

const limit = 6 * time.Second

func letters(random *rand.Rand, length int) string {
	text := make([]byte, length)
	for i := range text {
		text[i] = "ab"[random.Intn(2)]
	}
	return string(text)
}

func slowCount(text, pattern string) int {
	found := 0
	for i := range text {
		if strings.HasPrefix(text[i:], pattern) {
			found++
		}
	}
	return found
}

func replace(index *logindex.Index, number int, line string) {
	if err := index.Replace(number, line); err != nil {
		panic(fmt.Sprintf("Replace(%d, %q) failed: %v", number, line, err))
	}
}

func TestEveryAnswerMatchesASlowModel(t *testing.T) {
	random := rand.New(rand.NewSource(1))
	for range 150 {
		index := logindex.New()
		var model, patterns []string
		for range 60 {
			action := random.Intn(10)
			switch {
			case action == 0 || len(patterns) == 0:
				pattern := letters(random, 1+random.Intn(3))
				patterns = append(patterns, pattern)
				if err := index.Watch(pattern); err != nil {
					t.Fatalf("Watch(%q) failed: %v", pattern, err)
				}
			case action < 5 || len(model) == 0:
				line := letters(random, random.Intn(12))
				check(t, "Append", must(index.Append(line)), len(model))
				model = append(model, line)
			case action < 7:
				at := random.Intn(len(model))
				model[at] = letters(random, random.Intn(12))
				replace(index, at, model[at])
			}
			check(t, "Len", index.Len(), len(model))
			pattern := patterns[random.Intn(len(patterns))]
			from := random.Intn(len(model) + 1)
			to := from + random.Intn(len(model)-from+1)
			sum, first, busiest := 0, -1, from
			for i := from; i < len(model); i++ {
				n := slowCount(model[i], pattern)
				if n > 0 && first < 0 {
					first = i
				}
				if i < to {
					sum += n
					if n > slowCount(model[busiest], pattern) {
						busiest = i
					}
				}
			}
			context := fmt.Sprintf(" of %q in [%d, %d) of %q", pattern, from, to, model)
			check(t, "Count"+context, must(index.Count(pattern, from, to)), sum)
			check(t, "FirstLineWith"+context, must(index.FirstLineWith(pattern, from)), first)
			if from < to {
				check(t, "BusiestLine"+context, must(index.BusiestLine(pattern, from, to)), busiest)
			}
			if len(model) > 0 {
				at := random.Intn(len(model))
				check(t, "Line", must(index.Line(at)), model[at])
			}
			if t.Failed() {
				return
			}
		}
	}
}

func TestAPatternWatchedLateCountsTheLinesAlreadyThere(t *testing.T) {
	index := logindex.New()
	for i := range 100 {
		line := "zzz"
		if i%7 == 0 {
			line = "xyxyx"
		}
		must(index.Append(line))
	}
	for range 2 { // the second time, nothing changes
		if err := index.Watch("xyx"); err != nil {
			t.Fatalf("Watch failed: %v", err)
		}
		check(t, "Count", must(index.Count("xyx", 0, 100)), 15*2)
	}
	for from, want := range map[int]int{0: 0, 1: 7, 99: -1, 100: -1} {
		check(t, fmt.Sprintf("FirstLineWith from %d", from), must(index.FirstLineWith("xyx", from)), want)
	}
	check(t, "BusiestLine 0 100", must(index.BusiestLine("xyx", 0, 100)), 0)
	check(t, "BusiestLine 8 100", must(index.BusiestLine("xyx", 8, 100)), 14)
	check(t, "BusiestLine of zeros", must(index.BusiestLine("xyx", 8, 14)), 8)
}

func TestMatchesOverlapButNeverCrossLines(t *testing.T) {
	index := watching("abab", "ab")
	for _, line := range []string{"ababab", "ab", "ab"} {
		must(index.Append(line))
	}
	check(t, "Count abab", must(index.Count("abab", 0, 3)), 2)
	check(t, "Count ab", must(index.Count("ab", 0, 3)), 5)
	replace(index, 0, "")
	check(t, "Count abab after Replace", must(index.Count("abab", 0, 3)), 0)
	check(t, "FirstLineWith abab", must(index.FirstLineWith("abab", 0)), -1)
	check(t, "Line 0", must(index.Line(0)), "")
	if _, err := index.Append("ab\nab"); err == nil {
		t.Error("Append accepted a line break")
	}
	if index.Replace(1, "x\ny") == nil {
		t.Error("Replace accepted a line break")
	}
	check(t, "Len", index.Len(), 3)
	check(t, "Line 1", must(index.Line(1)), "ab")
}

func TestBadInputIsAnError(t *testing.T) {
	index := watching("e")
	must(index.Append("e"))
	must(index.Append("ee"))
	if index.Watch("") == nil {
		t.Error("Watch accepted an empty pattern")
	}
	for _, q := range []struct {
		pattern  string
		from, to int
	}{{"f", 0, 1}, {"e", 0, 3}, {"e", 2, 1}, {"e", -1, 1}} {
		if _, err := index.Count(q.pattern, q.from, q.to); err == nil {
			t.Errorf("Count accepted %v", q)
		}
		if _, err := index.BusiestLine(q.pattern, q.from, q.to); err == nil {
			t.Errorf("BusiestLine accepted %v", q)
		}
	}
	if _, err := index.BusiestLine("e", 1, 1); err == nil {
		t.Error("BusiestLine accepted an empty range")
	}
	if _, err := index.FirstLineWith("f", 0); err == nil {
		t.Error("FirstLineWith accepted a pattern that is not watched")
	}
	if _, err := index.FirstLineWith("e", 3); err == nil {
		t.Error("FirstLineWith accepted a line outside the log")
	}
	for _, number := range []int{-1, 2} {
		if index.Replace(number, "e") == nil {
			t.Errorf("Replace accepted line %d", number)
		}
		if _, err := index.Line(number); err == nil {
			t.Errorf("Line accepted %d", number)
		}
	}
	check(t, "Count of everything", must(index.Count("e", 0, 2)), 3)
	check(t, "Count of nothing", must(index.Count("e", 1, 1)), 0)
}

// ---- scale ----

func TestRangeQuestionsOverALargeLog(t *testing.T) {
	const size = 200_000
	random := rand.New(rand.NewSource(2))
	words := []string{"ERROR ", "WARN ", "INFO ", "timeout ", "user=42 ", "user=7 ", "ok ", "ab ", "ba "}
	index := watching("ERROR", "WARN", "timeout", "user=42", "ab")
	within(t, limit, func() {
		for range size {
			line := ""
			for range 6 {
				line += words[random.Intn(len(words))]
			}
			must(index.Append(line))
		}
	})
	within(t, limit, func() {
		total := 0
		for q := range 300_000 {
			from, to := random.Intn(size/4), size-random.Intn(size/4)
			total += must(index.Count("ERROR", from, to))
			if q%3 == 0 {
				replace(index, random.Intn(size), "ERROR ab ERROR")
			}
			total += must(index.BusiestLine("timeout", from, to))
		}
		if total <= 0 {
			t.Error("the answers add up to nothing")
		}
	})
}

func TestRareMatchesAreFoundWithoutAScan(t *testing.T) {
	const size = 300_000
	random := rand.New(rand.NewSource(3))
	index := watching("PANIC")
	within(t, limit, func() {
		for i := range size {
			must(index.Append(fmt.Sprint("INFO all good ", i)))
		}
		replace(index, size-1, "PANIC at the end")
		for range 200_000 {
			if line := must(index.FirstLineWith("PANIC", random.Intn(size))); line != size-1 {
				t.Fatalf("FirstLineWith = %d, want %d", line, size-1)
			}
		}
		replace(index, size-1, "calm again")
		check(t, "FirstLineWith", must(index.FirstLineWith("PANIC", 0)), -1)
	})
}

func TestRepetitiveLinesAreCountedWithKMP(t *testing.T) {
	many := strings.Repeat("a", 1_000_000)
	within(t, limit, func() {
		index := watching(many, many+"b")
		must(index.Append(strings.Repeat("a", 4_000_000)))
		check(t, "Count of a…a", must(index.Count(many, 0, 1)), 3_000_001)
		check(t, "Count of a…ab", must(index.Count(many+"b", 0, 1)), 0)
	})
}

func TestManyAppendsKeepAppendCheap(t *testing.T) {
	index := watching("x", "yy")
	within(t, limit, func() {
		for i := range 1_000_000 {
			line := "z"
			if i%1_000 == 0 {
				line = "xyyx"
			}
			must(index.Append(line))
		}
		check(t, "Count x", must(index.Count("x", 0, 1_000_000)), 2_000)
		check(t, "Count yy", must(index.Count("yy", 0, 1_000_000)), 1_000)
		check(t, "FirstLineWith x", must(index.FirstLineWith("x", 998_001)), 999_000)
	})
}
