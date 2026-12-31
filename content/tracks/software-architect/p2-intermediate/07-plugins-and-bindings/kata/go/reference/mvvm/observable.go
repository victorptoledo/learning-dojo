// Package mvvm holds the state and the rules of a screen, without the screen.
package mvvm

import (
	"slices"
)

// Observable is a value a view can bind to.
type Observable[T comparable] struct {
	value         T
	subscriptions []*subscription[T]
}

type subscription[T comparable] struct {
	notify func(T)
}

func NewObservable[T comparable](initial T) *Observable[T] {
	return &Observable[T]{value: initial}
}

func (o *Observable[T]) Get() T {
	return o.value
}

func (o *Observable[T]) Set(value T) {
	if value == o.value {
		return
	}
	o.value = value
	for _, s := range slices.Clone(o.subscriptions) {
		s.notify(value)
	}
}

// Subscribe calls the listener now and after every change; call the result to unsubscribe.
func (o *Observable[T]) Subscribe(listener func(T)) func() {
	added := &subscription[T]{notify: listener}
	o.subscriptions = append(o.subscriptions, added)
	listener(o.value)
	return func() {
		o.subscriptions = slices.DeleteFunc(o.subscriptions, func(s *subscription[T]) bool { return s == added })
	}
}
