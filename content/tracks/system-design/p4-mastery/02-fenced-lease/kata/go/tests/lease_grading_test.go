package lease_test

import (
	"errors"
	"fmt"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"dojo/lease"
)

const duration = 10 * time.Second

type world struct {
	*lease.Manager
	t     *testing.T
	clock *fakeClock
}

func newWorld(t *testing.T) world {
	t.Helper()
	clock := newFakeClock()
	manager, err := lease.NewManager(duration, clock.now)
	if err != nil {
		t.Fatalf("NewManager failed: %v", err)
	}
	return world{manager, t, clock}
}

func (w world) acquire(owner string, token int) lease.Lease {
	w.t.Helper()
	got, ok := w.TryAcquire(owner)
	if want := (lease.Lease{Owner: owner, Token: token, ExpiresAt: w.clock.now().Add(duration)}); !ok || got != want {
		w.t.Fatalf("TryAcquire(%q) = %+v, %v; want %+v", owner, got, ok, want)
	}
	return got
}

func (w world) wantBusy(owner string) {
	w.t.Helper()
	if got, ok := w.TryAcquire(owner); ok {
		w.t.Fatalf("TryAcquire(%q) gave %+v while a lease is live", owner, got)
	}
}

func (w world) wantNoRenewal(l lease.Lease, why string) {
	w.t.Helper()
	if got, ok := w.Renew(l); ok {
		w.t.Errorf("Renew gave %+v: %s", got, why)
	}
}

func write(t *testing.T, store *lease.FencedStore, key, value string, token int) {
	t.Helper()
	if err := store.Write(key, value, token); err != nil {
		t.Fatalf("Write(%q, %q, %d) failed: %v", key, value, token, err)
	}
}

func wantRead(t *testing.T, store *lease.FencedStore, key, want string) {
	t.Helper()
	if got, found := store.Read(key); !found || got != want {
		t.Errorf("Read(%q) = %q, %v; want %q", key, got, found, want)
	}
}

func TestALeaseBlocksEveryoneUntilItExpires(t *testing.T) {
	w := newWorld(t)
	a := w.acquire("a", 1)
	w.wantBusy("a") // even the holder must renew, not acquire
	w.clock.advance(duration - time.Millisecond)
	w.wantBusy("b")
	if got, ok := w.Current(); !ok || got != a {
		t.Errorf("Current() = %+v, %v; want %+v", got, ok, a)
	}
	w.clock.advance(time.Millisecond)
	if got, ok := w.Current(); ok {
		t.Errorf("Current() = %+v; it expired at exactly ExpiresAt", got)
	}
	w.acquire("b", 2)
}

func TestRenewingExtendsTheLeaseAndKeepsTheToken(t *testing.T) {
	w := newWorld(t)
	a := w.acquire("a", 1)
	for range 2 { // the second time, with the earlier copy of the same lease
		w.clock.advance(6 * time.Second)
		w.wantBusy("b")
		want := lease.Lease{Owner: "a", Token: 1, ExpiresAt: w.clock.now().Add(duration)}
		if got, ok := w.Renew(a); !ok || got != want {
			t.Fatalf("Renew = %+v, %v; want %+v", got, ok, want)
		}
	}
}

func TestAnExpiredOrSupersededLeaseCannotBeRenewed(t *testing.T) {
	w := newWorld(t)
	a := w.acquire("a", 1)
	w.clock.advance(duration)
	w.wantNoRenewal(a, "it is too late")
	b := w.acquire("b", 2)
	w.wantNoRenewal(a, "a's token is no longer the live one")
	if _, ok := w.Renew(b); !ok {
		t.Error("the live lease can be renewed")
	}
}

func TestReleasingLetsTheNextOwnerInWithAHigherToken(t *testing.T) {
	w := newWorld(t)
	a := w.acquire("a", 1)
	if !w.Release(a) {
		t.Error("Release of the live lease = false")
	}
	if w.Release(a) {
		t.Error("the lease was already released")
	}
	if got, ok := w.Current(); ok {
		t.Errorf("Current() = %+v after the release", got)
	}
	b := w.acquire("b", 2)
	if w.Release(a) {
		t.Error("a stale lease cannot release the live one")
	}
	if got, ok := w.Current(); !ok || got != b {
		t.Errorf("Current() = %+v, %v; want %+v", got, ok, b)
	}
	w.wantNoRenewal(a, "it was released")
}

func TestTokensStrictlyIncreaseAcrossEveryHandover(t *testing.T) {
	w := newWorld(t)
	for i := range 20 {
		l := w.acquire(fmt.Sprintf("w%d", i), i+1)
		if i%2 == 0 {
			w.Release(l)
		} else {
			w.clock.advance(11 * time.Second)
		}
	}
}

func TestTheStoreRejectsAHolderThatWokeUpAfterLosingItsLease(t *testing.T) {
	w := newWorld(t)
	var store lease.FencedStore
	a := w.acquire("a", 1)
	write(t, &store, "report", "A started", a.Token)
	w.clock.advance(15 * time.Second)
	b := w.acquire("b", 2)
	write(t, &store, "report", "B", b.Token)
	if err := store.Write("report", "A", a.Token); !errors.Is(err, lease.ErrStaleToken) {
		t.Errorf("a write with token 1 returned %v, want ErrStaleToken", err)
	}
	wantRead(t, &store, "report", "B")
	if store.HighestToken() != 2 {
		t.Errorf("HighestToken() = %d, want 2", store.HighestToken())
	}
}

func TestTheHolderMayWriteManyTimesAndNewerTokensAlwaysPass(t *testing.T) {
	var store lease.FencedStore
	if store.HighestToken() != 0 {
		t.Errorf("HighestToken() = %d before any write", store.HighestToken())
	}
	write(t, &store, "k", "1", 5)
	write(t, &store, "k", "2", 5)
	write(t, &store, "other", "x", 7)
	if err := store.Write("k", "3", 6); !errors.Is(err, lease.ErrStaleToken) {
		t.Errorf("a write with token 6 returned %v, want ErrStaleToken", err)
	}
	wantRead(t, &store, "k", "2") // a rejected write changes nothing
	if value, found := store.Read("missing"); found {
		t.Errorf("Read(missing) = %q", value)
	}
}

func TestItIsSafeToActOnlyBeforeTheMargin(t *testing.T) {
	w := newWorld(t)
	a := w.acquire("a", 1)
	margin := 2 * time.Second
	want := func(l lease.Lease, safe bool, when string) {
		t.Helper()
		if got := w.IsSafeToAct(l, margin); got != safe {
			t.Errorf("IsSafeToAct = %v %s", got, when)
		}
	}
	want(a, true, "with a new lease")
	w.clock.advance(8*time.Second - time.Millisecond)
	want(a, true, "just before the margin")
	w.clock.advance(time.Millisecond)
	want(a, false, "inside the safety margin")
	renewed, _ := w.Renew(a)
	want(renewed, true, "after a renewal")
	w.Release(renewed)
	want(renewed, false, "after the release")
}

func TestOnlyOneOfManyConcurrentCallersGetsTheLease(t *testing.T) {
	for range 50 {
		w := newWorld(t)
		var winners atomic.Int32
		var callers sync.WaitGroup
		start := make(chan struct{})
		for i := range 16 {
			callers.Go(func() {
				<-start
				if _, ok := w.TryAcquire(fmt.Sprintf("w%d", i)); ok {
					winners.Add(1)
				}
			})
		}
		close(start)
		callers.Wait()
		if winners.Load() != 1 {
			t.Fatalf("%d callers got the lease at the same time", winners.Load())
		}
	}
}

func TestALeaseMustLastAPositiveTime(t *testing.T) {
	for _, d := range []time.Duration{0, -time.Second} {
		if _, err := lease.NewManager(d, time.Now); err == nil {
			t.Errorf("a duration of %v was accepted", d)
		}
	}
}
