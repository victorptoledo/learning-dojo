package dojo_test

import (
	"slices"
	"testing"

	"dojo/kernel"
	"dojo/mvvm"
)

// fakePlugin notes that it started, then runs its body.
type fakePlugin struct {
	id       string
	requires []string
	started  *[]string
	body     func(*kernel.Context) error
}

func (p fakePlugin) ID() string         { return p.id }
func (p fakePlugin) Requires() []string { return p.requires }
func (p fakePlugin) Start(context *kernel.Context) error {
	*p.started = append(*p.started, p.id)
	if p.body == nil {
		return nil
	}
	return p.body(context)
}

func newKernel(t *testing.T, started *[]string, plugins ...fakePlugin) *kernel.Kernel {
	t.Helper()
	k := kernel.New()
	for _, plugin := range plugins {
		plugin.started = started
		if err := k.Register(plugin); err != nil {
			t.Fatal(err)
		}
	}
	return k
}

func TestAPluginStartsAfterTheOneItRequires(t *testing.T) {
	var started []string
	k := newKernel(t, &started, fakePlugin{id: "app", requires: []string{"db"}}, fakePlugin{id: "db"})
	if _, err := k.Start(); err != nil {
		t.Fatal(err)
	}
	if want := []string{"db", "app"}; !slices.Equal(started, want) {
		t.Errorf("started %v, want %v", started, want)
	}
}

func TestASubscriberSeesTheCurrentValueAndChanges(t *testing.T) {
	var seen []int
	count := mvvm.NewObservable(1)
	count.Subscribe(func(value int) { seen = append(seen, value) })
	count.Set(2)
	if want := []int{1, 2}; !slices.Equal(seen, want) {
		t.Errorf("seen %v, want %v", seen, want)
	}
}
