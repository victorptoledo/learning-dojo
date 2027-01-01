package resilient_test

import (
	"context"
	"testing"
	"time"

	"dojo/resilient"
)

func TestAWorkingCallIsReturned(t *testing.T) {
	retry := resilient.RetryPolicy{MaxAttempts: 3, InitialDelay: 10 * time.Millisecond, Multiplier: 2, MaxDelay: time.Second}
	client := resilient.NewResilientClient(retry, resilient.NewCircuitBreaker(5, 10*time.Second, time.Now), resilient.Sleep)
	answer := ""
	err := client.Execute(t.Context(), func(context.Context) error {
		answer = "pong"
		return nil
	})
	if err != nil || answer != "pong" {
		t.Errorf("got %q, %v, want pong", answer, err)
	}
}
