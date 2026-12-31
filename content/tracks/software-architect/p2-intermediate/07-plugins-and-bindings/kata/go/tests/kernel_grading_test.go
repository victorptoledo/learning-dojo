package dojo_test

import (
	"errors"
	"fmt"
	"slices"
	"testing"

	"dojo/kernel"
)

type clock interface{ Now() int }

type fixedClock int

func (c fixedClock) Now() int { return int(c) }

type greeter struct{ greeting string }

func provideClock(now int) func(*kernel.Context) error {
	return func(context *kernel.Context) error { return kernel.Provide[clock](context, fixedClock(now)) }
}

func wantStates(t *testing.T, k *kernel.Kernel, want ...kernel.Result) {
	t.Helper()
	if got, err := k.Start(); err != nil || !slices.Equal(got, want) {
		t.Errorf("Start() = %v, %v; want %v", got, err, want)
	}
}

func TestPluginsStartAfterWhatTheyRequireAndOtherwiseInRegistrationOrder(t *testing.T) {
	var started []string
	k := newKernel(t, &started,
		fakePlugin{id: "reports", requires: []string{"storage", "auth"}},
		fakePlugin{id: "auth", requires: []string{"storage"}},
		fakePlugin{id: "ui"}, fakePlugin{id: "storage"})
	wantStates(t, k, kernel.Result{ID: "ui", State: kernel.Started}, kernel.Result{ID: "storage", State: kernel.Started},
		kernel.Result{ID: "auth", State: kernel.Started}, kernel.Result{ID: "reports", State: kernel.Started})
	if want := []string{"ui", "storage", "auth", "reports"}; !slices.Equal(started, want) {
		t.Errorf("started %v, want %v", started, want)
	}
}

func TestPluginsShareServicesThroughTheKernelOnly(t *testing.T) {
	var started []string
	k := newKernel(t, &started,
		fakePlugin{id: "greeter", requires: []string{"clock"}, body: func(context *kernel.Context) error {
			found, ok := kernel.Lookup[clock](context)
			if !ok {
				return errors.New("no clock")
			}
			return kernel.Provide(context, greeter{fmt.Sprintf("hello at %d", found.Now())})
		}},
		fakePlugin{id: "clock", body: provideClock(42)})
	if _, err := k.Start(); err != nil {
		t.Fatal(err)
	}
	if got, ok := kernel.Service[greeter](k); !ok || got.greeting != "hello at 42" {
		t.Errorf("Service[greeter] = %v, %v", got, ok)
	}
	if got, ok := kernel.Service[string](k); ok {
		t.Errorf("Service[string] = %q, want none", got)
	}
}

func TestAFailingPluginIsIsolatedAndItsDependentsAreSkipped(t *testing.T) {
	var started []string
	k := newKernel(t, &started,
		fakePlugin{id: "broken", body: func(context *kernel.Context) error {
			return errors.Join(provideClock(1)(context), errors.New("boom"))
		}},
		fakePlugin{id: "needs-broken", requires: []string{"broken"}},
		fakePlugin{id: "indirect", requires: []string{"needs-broken"}},
		fakePlugin{id: "fine"})
	wantStates(t, k, kernel.Result{ID: "broken", State: kernel.Failed}, kernel.Result{ID: "needs-broken", State: kernel.Skipped},
		kernel.Result{ID: "indirect", State: kernel.Skipped}, kernel.Result{ID: "fine", State: kernel.Started})
	if want := []string{"broken", "fine"}; !slices.Equal(started, want) {
		t.Errorf("started %v, want %v", started, want)
	}
	if _, ok := kernel.Service[clock](k); ok {
		t.Error("services of a failed plugin should be discarded")
	}
}

func TestAMissingRequirementSkipsThePlugin(t *testing.T) {
	var started []string
	k := newKernel(t, &started, fakePlugin{id: "export", requires: []string{"pdf"}}, fakePlugin{id: "core"})
	wantStates(t, k, kernel.Result{ID: "export", State: kernel.Skipped}, kernel.Result{ID: "core", State: kernel.Started})
	if !slices.Equal(started, []string{"core"}) {
		t.Errorf("started %v, want only core", started)
	}
}

func TestDuplicateIDsAreRefused(t *testing.T) {
	var started []string
	if err := newKernel(t, &started, fakePlugin{id: "a"}).Register(fakePlugin{id: "a"}); err == nil {
		t.Error("a second plugin with the same id should be an error")
	}
}

func TestACycleIsReportedBeforeAnythingStarts(t *testing.T) {
	var started []string
	k := newKernel(t, &started, fakePlugin{id: "free"},
		fakePlugin{id: "x", requires: []string{"y"}}, fakePlugin{id: "y", requires: []string{"x"}})
	if _, err := k.Start(); err == nil || len(started) != 0 {
		t.Errorf("Start() returned %v after starting %v", err, started)
	}
}

func TestAServiceCanBeProvidedOnlyOnce(t *testing.T) {
	var started []string
	k := newKernel(t, &started, fakePlugin{id: "c1", body: provideClock(1)}, fakePlugin{id: "c2", body: provideClock(2)})
	wantStates(t, k, kernel.Result{ID: "c1", State: kernel.Started}, kernel.Result{ID: "c2", State: kernel.Failed})
	if got, ok := kernel.Service[clock](k); !ok || got.Now() != 1 {
		t.Errorf("Service[clock] = %v, %v; want the first clock", got, ok)
	}
}
