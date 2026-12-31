// Package weather asks several stations for the temperature.
package weather

import (
	"context"
	"errors"
	"fmt"
	"sync"
	"time"
)

// ErrNoStations is returned when there is nobody to ask.
var ErrNoStations = errors.New("no stations")

// Station returns a temperature, or ctx.Err() as soon as ctx is done.
type Station func(ctx context.Context) (float64, error)

// Ask calls one station and gives it at most limit.
func Ask(ctx context.Context, station Station, limit time.Duration) (float64, error) {
	ctx, cancel := context.WithTimeout(ctx, limit)
	defer cancel()
	temperature, err := station(ctx)
	if err != nil {
		return 0, fmt.Errorf("ask station: %w", err)
	}
	return temperature, nil
}

// All asks every station at once; the first failure cancels the others.
func All(ctx context.Context, stations []Station) ([]float64, error) {
	ctx, cancel := context.WithCancelCause(ctx)
	defer cancel(nil)
	temperatures := make([]float64, len(stations))
	var wg sync.WaitGroup
	for i, station := range stations {
		wg.Go(func() {
			temperature, err := station(ctx)
			if err != nil {
				cancel(err) // only the first call counts
				return
			}
			temperatures[i] = temperature
		})
	}
	wg.Wait()
	if ctx.Err() != nil {
		return nil, context.Cause(ctx)
	}
	return temperatures, nil
}

// First returns the first temperature that arrives.
func First(ctx context.Context, stations []Station) (float64, error) {
	if len(stations) == 0 {
		return 0, ErrNoStations
	}
	ctx, cancel := context.WithCancel(ctx)
	defer cancel()
	type result struct {
		temperature float64
		err         error
	}
	results := make(chan result, len(stations)) // room for the losers too
	for _, station := range stations {
		go func() {
			temperature, err := station(ctx)
			results <- result{temperature, err}
		}()
	}
	var failures []error
	for range stations {
		r := <-results
		if r.err == nil {
			return r.temperature, nil
		}
		failures = append(failures, r.err)
	}
	return 0, errors.Join(failures...)
}
