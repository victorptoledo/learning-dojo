package lease_test

import (
	"testing"
	"time"

	"dojo/lease"
)

func TestTheFirstLeaseGetsTokenOneAndBlocksOthers(t *testing.T) {
	leases, err := lease.NewManager(10*time.Second, newFakeClock().now)
	if err != nil {
		t.Fatal(err)
	}
	if got, ok := leases.TryAcquire("worker-a"); !ok || got.Token != 1 {
		t.Errorf("TryAcquire = %+v, %v; want token 1", got, ok)
	}
	if got, ok := leases.TryAcquire("worker-b"); ok {
		t.Errorf("worker-b got %+v while a lease is live", got)
	}
}
