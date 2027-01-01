package resilient_test

import (
	"cmp"
	"context"
	"errors"
	"fmt"
	"slices"
	"testing"
	"time"

	"dojo/resilient"
)

const openFor = 30 * time.Second

var (
	retry   = resilient.RetryPolicy{MaxAttempts: 5, InitialDelay: 100 * time.Millisecond, Multiplier: 2, MaxDelay: 500 * time.Millisecond}
	errDown = fmt.Errorf("the card service is down: %w", resilient.ErrTransient)
)

// service fails a number of times, and counts its calls.
type service struct {
	failures, calls int
	err             error
}

func (s *service) call() error {
	s.calls++
	if s.calls <= s.failures {
		return cmp.Or(s.err, errDown)
	}
	return nil
}

// execute runs the service through a client, and returns its error and the waits.
func execute(t *testing.T, threshold int, s *service) ([]time.Duration, error) {
	t.Helper()
	var sleeps []time.Duration
	breaker := resilient.NewCircuitBreaker(threshold, openFor, newFakeClock().now)
	client := resilient.NewResilientClient(retry, breaker, func(_ context.Context, d time.Duration) error {
		sleeps = append(sleeps, d)
		return nil
	})
	err := client.Execute(t.Context(), func(context.Context) error { return s.call() })
	return sleeps, err
}

func start(threshold int) (*resilient.CircuitBreaker, *fakeClock) {
	clock := newFakeClock()
	return resilient.NewCircuitBreaker(threshold, openFor, clock.now), clock
}

func wantCall(t *testing.T, breaker *resilient.CircuitBreaker, action func() error, want error) {
	t.Helper()
	if err := breaker.Call(action); !errors.Is(err, want) {
		t.Errorf("Call = %v, want %v", err, want)
	}
}

func wantState(t *testing.T, breaker *resilient.CircuitBreaker, want resilient.State) {
	t.Helper()
	if got := breaker.State(); got != want {
		t.Errorf("state %v, want %v", got, want)
	}
}

func down() error { return errDown }
func ok() error   { return nil }

func TestDelaysGrowExponentiallyAndAreCapped(t *testing.T) {
	for attempt, want := range map[int]int64{1: 0, 2: 100, 3: 200, 4: 400, 5: 500, 9: 500} {
		if got := retry.DelayBefore(attempt); got.Milliseconds() != want {
			t.Errorf("DelayBefore(%d) = %v, want %d ms", attempt, got, want)
		}
	}
}

func TestTransientFailuresAreRetriedWithTheBackoffDelays(t *testing.T) {
	flaky := &service{failures: 2}
	sleeps, err := execute(t, 10, flaky)
	if err != nil || flaky.calls != 3 {
		t.Errorf("%d calls, %v, want 3 calls and no error", flaky.calls, err)
	}
	if want := []time.Duration{100 * time.Millisecond, 200 * time.Millisecond}; !slices.Equal(sleeps, want) {
		t.Errorf("sleeps %v, want %v", sleeps, want)
	}
}

func TestPermanentFailuresAreNotRetried(t *testing.T) {
	bug := errors.New("400: bad request")
	wrong := &service{failures: 9, err: bug}
	sleeps, err := execute(t, 10, wrong)
	if !errors.Is(err, bug) || wrong.calls != 1 || len(sleeps) != 0 {
		t.Errorf("%d calls, sleeps %v, %v, want one call and %v", wrong.calls, sleeps, err, bug)
	}
}

func TestAfterTheLastAttemptTheLastFailureIsReturned(t *testing.T) {
	broken := &service{failures: 99}
	sleeps, err := execute(t, 10, broken)
	if !errors.Is(err, errDown) || broken.calls != 5 || len(sleeps) != 4 {
		t.Errorf("%d calls, sleeps %v, %v, want 5 calls, 4 sleeps and %v", broken.calls, sleeps, err, errDown)
	}
}

func TestRetriesStopAsSoonAsTheCircuitOpens(t *testing.T) {
	broken := &service{failures: 99}
	sleeps, err := execute(t, 2, broken)
	if !errors.Is(err, resilient.ErrCircuitOpen) || broken.calls != 2 || len(sleeps) != 2 {
		t.Errorf("%d calls, sleeps %v, %v, want 2 calls, 2 sleeps and an open circuit", broken.calls, sleeps, err)
	}
}

func TestACancelledContextEndsTheWait(t *testing.T) {
	ctx, cancel := context.WithCancel(t.Context())
	slow := resilient.RetryPolicy{MaxAttempts: 5, InitialDelay: time.Minute, Multiplier: 2, MaxDelay: time.Hour}
	client := resilient.NewResilientClient(slow, resilient.NewCircuitBreaker(10, openFor, time.Now), resilient.Sleep)
	err := client.Execute(ctx, func(context.Context) error {
		cancel()
		return errDown
	})
	if !errors.Is(err, context.Canceled) {
		t.Errorf("Execute = %v, want %v", err, context.Canceled)
	}
}

func TestTheBreakerOpensAfterConsecutiveFailuresAndFailsFast(t *testing.T) {
	breaker, _ := start(3)
	broken := &service{failures: 99}
	for range 3 {
		wantState(t, breaker, resilient.Closed)
		wantCall(t, breaker, broken.call, errDown)
	}
	wantState(t, breaker, resilient.Open)
	wantCall(t, breaker, broken.call, resilient.ErrCircuitOpen)
	if broken.calls != 3 {
		t.Errorf("%d calls, want 3: an open circuit does not call the dependency", broken.calls)
	}
}

func TestASuccessResetsTheFailureCount(t *testing.T) {
	breaker, _ := start(3)
	for _, action := range []func() error{down, down, ok, down, down} {
		breaker.Call(action)
	}
	wantState(t, breaker, resilient.Closed) // only consecutive failures count
}

func TestAfterTheOpenDurationOneTrialCallDecides(t *testing.T) {
	breaker, clock := start(2)
	wantCall(t, breaker, down, errDown)
	wantCall(t, breaker, down, errDown)
	clock.advance(openFor - time.Second)
	wantState(t, breaker, resilient.Open)
	clock.advance(time.Second)
	wantState(t, breaker, resilient.HalfOpen)
	wantCall(t, breaker, down, errDown)
	wantState(t, breaker, resilient.Open) // a failed trial opens it again
	clock.advance(openFor)
	wantCall(t, breaker, ok, nil)
	wantState(t, breaker, resilient.Closed)
	wantCall(t, breaker, down, errDown)
	wantState(t, breaker, resilient.Closed) // the count starts again
}

func TestCallsOverlap(t *testing.T) {
	breaker, _ := start(1)
	started, finish, first := make(chan struct{}), make(chan struct{}), make(chan error, 1)
	go func() {
		first <- breaker.Call(func() error {
			close(started)
			<-finish
			return nil
		})
	}()
	select {
	case <-started:
	case <-time.After(5 * time.Second):
		t.Fatal("the first call did not start")
	}
	second := make(chan error, 1)
	go func() { second <- breaker.Call(ok) }()
	select {
	case err := <-second:
		if err != nil {
			t.Error(err)
		}
	case <-time.After(2 * time.Second):
		t.Error("the second call waits for the first one")
	}
	close(finish)
	if err := <-first; err != nil {
		t.Error(err)
	}
}

func TestOnlyOneTrialRunsAtATime(t *testing.T) {
	breaker, clock := start(1)
	wantCall(t, breaker, down, errDown)
	clock.advance(openFor)
	called := false
	err := breaker.Call(func() error {
		other := make(chan error, 1)
		go func() {
			other <- breaker.Call(func() error {
				called = true
				return nil
			})
		}()
		select {
		case err := <-other:
			if !errors.Is(err, resilient.ErrCircuitOpen) || called {
				t.Errorf("a call during the trial: %v, called %t, want %v", err, called, resilient.ErrCircuitOpen)
			}
		case <-time.After(2 * time.Second):
			t.Error("a call during the trial waits for it")
		}
		return nil
	})
	if err != nil {
		t.Errorf("the trial: %v", err)
	}
	wantState(t, breaker, resilient.Closed)
}
