package weather_test

import (
	"context"
	"errors"
	"slices"
	"testing"
	"testing/synctest"
	"time"

	"dojo/weather"
)

var errStorm = errors.New("storm")

// station answers after a delay, or as soon as its context ends.
func station(delay time.Duration, temperature float64, err error) weather.Station {
	return func(ctx context.Context) (float64, error) {
		select {
		case <-time.After(delay):
			return temperature, err
		case <-ctx.Done():
			return 0, ctx.Err()
		}
	}
}

func took(t *testing.T, start time.Time, want time.Duration) {
	t.Helper()
	if got := time.Since(start); got != want {
		t.Errorf("it took %v, want %v", got, want)
	}
}

func TestAskGivesUpAfterTheLimit(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		start := time.Now()
		_, err := weather.Ask(t.Context(), station(time.Hour, 20, nil), 2*time.Second)
		if !errors.Is(err, context.DeadlineExceeded) {
			t.Errorf("Ask = %v, want DeadlineExceeded", err)
		}
		took(t, start, 2*time.Second)
	})
}

func TestAskKeepsTheCallersContext(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		ctx, cancel := context.WithTimeout(t.Context(), time.Second)
		defer cancel()
		start := time.Now()
		if _, err := weather.Ask(ctx, station(time.Hour, 20, nil), time.Minute); err == nil {
			t.Error("Ask = nil error, want the caller's deadline")
		}
		took(t, start, time.Second)
	})
}

func TestAskWrapsTheError(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		_, err := weather.Ask(t.Context(), station(0, 0, errStorm), time.Second)
		if !errors.Is(err, errStorm) || err.Error() != "ask station: storm" {
			t.Errorf("Ask = %v, want \"ask station: storm\"", err)
		}
	})
}

func TestAllAsksAtOnceAndKeepsTheOrder(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		start := time.Now()
		got, err := weather.All(t.Context(), []weather.Station{
			station(3*time.Second, 30, nil), station(time.Second, 10, nil), station(2*time.Second, 20, nil),
		})
		if want := []float64{30, 10, 20}; err != nil || !slices.Equal(got, want) {
			t.Errorf("All = %v, %v, want %v", got, err, want)
		}
		took(t, start, 3*time.Second)
	})
}

func TestAllStopsAtTheFirstFailure(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		start := time.Now()
		got, err := weather.All(t.Context(), []weather.Station{
			station(time.Hour, 10, nil), station(time.Second, 0, errStorm), station(time.Hour, 20, nil),
		})
		if got != nil || !errors.Is(err, errStorm) {
			t.Errorf("All = %v, %v, want nil and the storm", got, err)
		}
		took(t, start, time.Second)
	})
}

func TestAllEndsWithTheCallersContext(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		ctx, cancel := context.WithTimeout(t.Context(), time.Second)
		defer cancel()
		_, err := weather.All(ctx, []weather.Station{station(time.Hour, 10, nil)})
		if !errors.Is(err, context.DeadlineExceeded) {
			t.Errorf("All = %v, want DeadlineExceeded", err)
		}
	})
}

func TestFirstReturnsTheFastestSuccess(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		start := time.Now()
		got, err := weather.First(t.Context(), []weather.Station{
			station(time.Hour, 10, nil), station(time.Second, 0, errStorm), station(2*time.Second, 20, nil),
		})
		if got != 20 || err != nil {
			t.Errorf("First = %v, %v, want 20, nil", got, err)
		}
		took(t, start, 2*time.Second)
		// The bubble also checks that the slow station was cancelled and nobody is blocked.
		synctest.Wait()
		took(t, start, 2*time.Second)
	})
}

func TestFirstJoinsEveryFailure(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		errFog := errors.New("fog")
		_, err := weather.First(t.Context(), []weather.Station{
			station(time.Second, 0, errStorm), station(0, 0, errFog),
		})
		if !errors.Is(err, errStorm) || !errors.Is(err, errFog) {
			t.Errorf("First = %v, want both errors", err)
		}
	})
}

func TestNoStations(t *testing.T) {
	if _, err := weather.First(t.Context(), nil); !errors.Is(err, weather.ErrNoStations) {
		t.Errorf("First = %v, want ErrNoStations", err)
	}
	if got, err := weather.All(t.Context(), nil); len(got) != 0 || err != nil {
		t.Errorf("All = %v, %v, want none, nil", got, err)
	}
}
