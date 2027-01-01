package tracker

// Tracker has the rules of the issue tracker, with everything in memory.
type Tracker struct {
	// TODO: the projects and their issues, and what protects them from concurrent requests.
}

func NewTracker() *Tracker {
	return &Tracker{}
}

func (t *Tracker) CreateProject(project Project) error {
	panic("todo store the project, unless its key is taken")
}

func (t *Tracker) CreateIssue(projectKey string, request NewIssue) (Issue, error) {
	panic("todo store an issue with the next number")
}

func (t *Tracker) Get(projectKey string, number int) (Issue, error) {
	panic("todo find the issue")
}

func (t *Tracker) Search(projectKey string, search Search) (IssuePage, error) {
	panic("todo filter the issues and cut one page")
}

// Patch applies a merge patch if expectedVersion is the issue's current version.
func (t *Tracker) Patch(projectKey string, number int, expectedVersion *int, patch map[string]any) (Issue, error) {
	panic("todo check the version, then the fields, then store")
}
