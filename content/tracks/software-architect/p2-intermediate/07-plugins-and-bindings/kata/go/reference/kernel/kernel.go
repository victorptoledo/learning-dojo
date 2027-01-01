package kernel

import (
	"fmt"
	"maps"
	"reflect"
	"slices"
)

// Kernel registers plugins and starts them.
type Kernel struct {
	plugins  []Plugin
	services map[reflect.Type]any
}

func New() *Kernel {
	return &Kernel{services: map[reflect.Type]any{}}
}

func (k *Kernel) Register(plugin Plugin) error {
	if k.has(plugin.ID()) {
		return fmt.Errorf("duplicate plugin id %s", plugin.ID())
	}
	k.plugins = append(k.plugins, plugin)
	return nil
}

func (k *Kernel) Start() ([]Result, error) {
	order, err := k.order()
	if err != nil {
		return nil, err
	}
	states := map[string]State{}
	var results []Result
	for _, plugin := range order {
		state := k.run(plugin, states)
		states[plugin.ID()] = state
		results = append(results, Result{ID: plugin.ID(), State: state})
	}
	return results, nil
}

// order works the whole order out first, so a cycle is reported before anything starts.
func (k *Kernel) order() ([]Plugin, error) {
	waiting, handled := slices.Clone(k.plugins), map[string]bool{}
	var order []Plugin
	for len(waiting) > 0 {
		next := slices.IndexFunc(waiting, func(plugin Plugin) bool {
			ready := true
			for _, id := range plugin.Requires() {
				if !k.has(id) {
					return true
				}
				ready = ready && handled[id]
			}
			return ready
		})
		if next < 0 {
			return nil, fmt.Errorf("dependency cycle among %d plugins, %s first", len(waiting), waiting[0].ID())
		}
		handled[waiting[next].ID()] = true
		order = append(order, waiting[next])
		waiting = slices.Delete(waiting, next, next+1)
	}
	return order, nil
}

func (k *Kernel) has(id string) bool {
	return slices.ContainsFunc(k.plugins, func(plugin Plugin) bool { return plugin.ID() == id })
}

func (k *Kernel) run(plugin Plugin, states map[string]State) State {
	for _, id := range plugin.Requires() {
		if states[id] != Started {
			return Skipped
		}
	}
	context := &Context{services: k.services, provided: map[reflect.Type]any{}}
	if err := plugin.Start(context); err != nil {
		return Failed
	}
	maps.Copy(k.services, context.provided)
	return Started
}

// Context is what the kernel offers a starting plugin: a registry of services.
type Context struct {
	services map[reflect.Type]any // the kernel's
	provided map[reflect.Type]any // this plugin's, kept apart until it has started
}

// Provide registers a service under the type T.
func Provide[T any](context *Context, service T) error {
	kind := reflect.TypeFor[T]()
	if context.services[kind] != nil || context.provided[kind] != nil {
		return fmt.Errorf("%v is already provided", kind)
	}
	context.provided[kind] = service
	return nil
}

// Lookup finds the service of type T.
func Lookup[T any](context *Context) (T, bool) {
	kind := reflect.TypeFor[T]()
	if service, ok := context.provided[kind].(T); ok {
		return service, true
	}
	service, ok := context.services[kind].(T)
	return service, ok
}

// Service finds the service of type T from outside the plugins.
func Service[T any](k *Kernel) (T, bool) {
	service, ok := k.services[reflect.TypeFor[T]()].(T)
	return service, ok
}
