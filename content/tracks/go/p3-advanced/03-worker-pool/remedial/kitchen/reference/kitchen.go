// Package kitchen shares work between goroutines.
package kitchen

import "sync"

// Cook prepares every order with at most cooks calls at once; dishes[i] is for orders[i].
func Cook(orders []string, cooks int, prepare func(string) string) []string {
	dishes := make([]string, len(orders))
	next := make(chan int)
	var wg sync.WaitGroup
	for range max(cooks, 1) {
		wg.Go(func() {
			for i := range next {
				dishes[i] = prepare(orders[i])
			}
		})
	}
	for i := range orders {
		next <- i
	}
	close(next)
	wg.Wait()
	return dishes
}

// Merge sends the values of every source on one channel and closes it after the last one.
func Merge[T any](sources ...<-chan T) <-chan T {
	out := make(chan T)
	var wg sync.WaitGroup
	for _, source := range sources {
		wg.Go(func() {
			for v := range source {
				out <- v
			}
		})
	}
	go func() {
		wg.Wait()
		close(out)
	}()
	return out
}
