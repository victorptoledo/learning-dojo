// Package weather asks several stations for the temperature.
package weather

import (
	"context"
	"errors"
	"time"
)

// ErrNoStations is returned when there is nobody to ask.
var ErrNoStations = errors.New("no stations")

// Station returns a temperature, or ctx.Err() as soon as ctx is done.
type Station func(ctx context.Context) (float64, error)

// Ask calls one station and gives it at most limit.
func Ask(ctx context.Context, station Station, limit time.Duration) (float64, error) {
	panic("todo: write Ask")
}

// All asks every station at once; the first failure cancels the others.
func All(ctx context.Context, stations []Station) ([]float64, error) {
	panic("todo: write All")
}

// First returns the first temperature that arrives.
func First(ctx context.Context, stations []Station) (float64, error) {
	panic("todo: write First")
}
