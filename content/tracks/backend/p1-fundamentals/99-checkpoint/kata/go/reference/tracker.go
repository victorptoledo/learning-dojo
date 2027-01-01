package tracker

import (
	"fmt"
	"strings"
	"sync"
)

// Tracker has the rules of the issue tracker, with everything in memory.
type Tracker struct {
	mu       sync.Mutex
	projects map[string]*project
}

type project struct {
	Project
	issues []Issue
}

func NewTracker() *Tracker {
	return &Tracker{projects: map[string]*project{}}
}

func (t *Tracker) CreateProject(request Project) error {
	t.mu.Lock()
	defer t.mu.Unlock()
	if _, taken := t.projects[request.Key]; taken {
		return duplicateProject(request.Key)
	}
	t.projects[request.Key] = &project{Project: request}
	return nil
}

func (t *Tracker) CreateIssue(projectKey string, request NewIssue) (Issue, error) {
	t.mu.Lock()
	defer t.mu.Unlock()
	project, ok := t.projects[projectKey]
	if !ok {
		return Issue{}, projectNotFound(projectKey)
	}
	number := len(project.issues) + 1
	issue := Issue{
		Key: fmt.Sprintf("%s-%d", projectKey, number), Number: number, Title: request.Title,
		Status: Open, Assignee: request.Assignee,
	}
	project.issues = append(project.issues, issue)
	return issue, nil
}

func (t *Tracker) Get(projectKey string, number int) (Issue, error) {
	t.mu.Lock()
	defer t.mu.Unlock()
	issue, err := t.find(projectKey, number)
	if err != nil {
		return Issue{}, err
	}
	return *issue, nil
}

func (t *Tracker) Search(projectKey string, search Search) (IssuePage, error) {
	t.mu.Lock()
	defer t.mu.Unlock()
	project, ok := t.projects[projectKey]
	if !ok {
		return IssuePage{}, projectNotFound(projectKey)
	}
	found := []Issue{}
	for _, issue := range project.issues {
		if search.Status != "" && issue.Status != search.Status {
			continue
		}
		if search.Assignee != "" && (issue.Assignee == nil || *issue.Assignee != search.Assignee) {
			continue
		}
		found = append(found, issue)
	}
	start := min(search.Page*search.Size, len(found))
	end := min(start+search.Size, len(found))
	return IssuePage{found[start:end], search.Page, search.Size, len(found)}, nil
}

// Patch applies a merge patch if expectedVersion is the issue's current version.
func (t *Tracker) Patch(projectKey string, number int, expectedVersion *int, patch map[string]any) (Issue, error) {
	t.mu.Lock()
	defer t.mu.Unlock()
	issue, err := t.find(projectKey, number)
	if err != nil {
		return Issue{}, err
	}
	if expectedVersion == nil {
		return Issue{}, errIfMatchRequired
	}
	if *expectedVersion != issue.Version {
		return Issue{}, staleIssue(issue.Version)
	}
	changed, err := patched(*issue, patch)
	if err != nil {
		return Issue{}, err
	}
	changed.Version++
	*issue = changed
	return changed, nil
}

// find needs the lock.
func (t *Tracker) find(projectKey string, number int) (*Issue, error) {
	project, ok := t.projects[projectKey]
	if !ok {
		return nil, projectNotFound(projectKey)
	}
	if number < 1 || number > len(project.issues) {
		return nil, issueNotFound(projectKey, number)
	}
	return &project.issues[number-1], nil
}

// patched returns a copy of the issue with the fields of the patch, or a 400.
func patched(issue Issue, patch map[string]any) (Issue, error) {
	for name, value := range patch {
		text, isText := value.(string)
		switch name {
		case "title":
			if strings.TrimSpace(text) == "" {
				return Issue{}, badRequest("title must not be blank")
			}
			issue.Title = strings.TrimSpace(text)
		case "status":
			if !Status(text).Valid() {
				return Issue{}, badRequest("unknown status %v", value)
			}
			issue.Status = Status(text)
		case "assignee":
			if value != nil && !isText {
				return Issue{}, badRequest("assignee must be a text")
			}
			issue.Assignee = trimmed(&text)
		default:
			return Issue{}, badRequest("cannot change %s", name)
		}
	}
	return issue, nil
}
