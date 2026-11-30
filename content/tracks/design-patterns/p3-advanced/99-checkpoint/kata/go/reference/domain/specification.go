package domain

// Specification is a business rule that can be named, tested alone and combined with others.
type Specification[T any] func(candidate T) bool

// IsSatisfiedBy tells whether candidate meets the rule.
func (s Specification[T]) IsSatisfiedBy(candidate T) bool { return s(candidate) }

// And is met when both rules are.
func (s Specification[T]) And(other Specification[T]) Specification[T] {
	return func(candidate T) bool { return s(candidate) && other(candidate) }
}

// Or is met when either rule is.
func (s Specification[T]) Or(other Specification[T]) Specification[T] {
	return func(candidate T) bool { return s(candidate) || other(candidate) }
}

// Not is met when the rule is not.
func (s Specification[T]) Not() Specification[T] {
	return func(candidate T) bool { return !s(candidate) }
}
