// Package mvvm holds the state and the rules of a screen, without the screen.
package mvvm

// Observable is a value a view can bind to.
type Observable[T comparable] struct {
	value T
}

func NewObservable[T comparable](initial T) *Observable[T] {
	return &Observable[T]{value: initial}
}

func (o *Observable[T]) Get() T {
	return o.value
}

func (o *Observable[T]) Set(value T) {
	panic("todo change the value and notify")
}

// Subscribe calls the listener now and after every change; call the result to unsubscribe.
func (o *Observable[T]) Subscribe(listener func(T)) func() {
	panic("todo add the listener")
}
