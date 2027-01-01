package desk

// API is an in-memory articles API that answers with the right status codes; see the README.
type API struct {
}

func NewAPI() *API {
	panic("todo ")
}

// Seed stores an article directly, as version 1, for tests and seed data.
func (a *API) Seed(id int64, title string) {
	panic("todo ")
}

func (a *API) Handle(request Request) Response {
	panic("todo follow the table of the README from top to bottom")
}
