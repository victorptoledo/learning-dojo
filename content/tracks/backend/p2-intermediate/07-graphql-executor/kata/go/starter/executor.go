package graphql

// Executor validates and executes queries against the schema in the README, batching every level.
type Executor struct {
	store    Store
	maxDepth int
}

func NewExecutor(store Store, maxDepth int) *Executor { return &Executor{store, maxDepth} }

// Execute returns the data and the field errors, or only errors when the query is not valid.
func (e *Executor) Execute(query []Field) Result {
	panic("todo validate the query, then execute it")
}
