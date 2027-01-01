package capacity_test

import (
	"math"
	"testing"

	"dojo/capacity"
)

func TestTenMillionUsersWithTwentyRequestsADay(t *testing.T) {
	if got, err := capacity.RequestsPerSecond(10_000_000, 20); err != nil || got != 2315 {
		t.Errorf("RequestsPerSecond = %d, %v; want 2315", got, err)
	}
}

func TestTwoReplicasAt99Percent(t *testing.T) {
	if got, err := capacity.Parallel(0.99, 2); err != nil || math.Abs(got-0.9999) > 1e-12 {
		t.Errorf("Parallel = %v, %v; want 0.9999", got, err)
	}
}
