package ratelimit_test

import (
	"testing"
	"time"

	"dojo/ratelimit"
)

func TestTwoTokensThenARefusal(t *testing.T) {
	bucket, err := ratelimit.NewTokenBucket(ratelimit.Rate{Capacity: 2, Tokens: 1, Period: time.Minute}, time.Now)
	if err != nil {
		t.Fatal(err)
	}
	for i, want := range []bool{true, true, false} {
		if got := bucket.TryAcquire(1); got != want {
			t.Errorf("request %d: %t, want %t", i+1, got, want)
		}
	}
}
