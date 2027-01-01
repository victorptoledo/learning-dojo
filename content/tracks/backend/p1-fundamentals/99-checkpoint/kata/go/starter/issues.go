package tracker

import (
	"fmt"
	"net/http"
	"regexp"
	"strings"
)

// Status is OPEN, IN_PROGRESS or DONE.
type Status string

const (
	Open       Status = "OPEN"
	InProgress Status = "IN_PROGRESS"
	Done       Status = "DONE"
)

// Valid reports whether the status is a known one.
func (s Status) Valid() bool { return s == Open || s == InProgress || s == Done }

// Project is a project, and the body of POST /projects.
type Project struct {
	Key  string `json:"key"`
	Name string `json:"name"`
}

// NewIssue is the body of POST /projects/{key}/issues.
type NewIssue struct {
	Title    string  `json:"title"`
	Assignee *string `json:"assignee"`
}

// Issue is an issue; Version grows by one on every change.
type Issue struct {
	Key      string  `json:"key"`
	Number   int     `json:"number"`
	Title    string  `json:"title"`
	Status   Status  `json:"status"`
	Assignee *string `json:"assignee"`
	Version  int     `json:"version"`
}

// Search is what a list is filtered by ("" for no filter), and which page of it to give.
type Search struct {
	Status     Status
	Assignee   string
	Page, Size int
}

// IssuePage is one page of a list; Total counts the issues of every page.
type IssuePage struct {
	Items []Issue `json:"items"`
	Page  int     `json:"page"`
	Size  int     `json:"size"`
	Total int     `json:"total"`
}

var projectKey = regexp.MustCompile(`^[A-Z]{2,10}$`)

// Validated returns the project with its name trimmed, or a 400.
func (p Project) Validated() (Project, error) {
	p.Name = strings.TrimSpace(p.Name)
	if !projectKey.MatchString(p.Key) || p.Name == "" {
		return Project{}, badRequest("key must be 2 to 10 capital letters, and name not blank")
	}
	return p, nil
}

// Validated returns the issue with its texts trimmed (no assignee when it is blank), or a 400.
func (n NewIssue) Validated() (NewIssue, error) {
	n.Title = strings.TrimSpace(n.Title)
	if n.Title == "" || len(n.Title) > 200 {
		return NewIssue{}, badRequest("title must have 1 to 200 characters")
	}
	n.Assignee = trimmed(n.Assignee)
	return n, nil
}

// trimmed is nil for a text that is nil or blank.
func trimmed(text *string) *string {
	if text == nil || strings.TrimSpace(*text) == "" {
		return nil
	}
	return new(strings.TrimSpace(*text))
}

// Error is an error with the status of its answer.
type Error struct {
	Status int
	Detail string
}

func (e *Error) Error() string { return e.Detail }

var errIfMatchRequired = &Error{http.StatusPreconditionRequired, "send If-Match with the issue's ETag"}

func badRequest(format string, args ...any) error {
	return &Error{http.StatusBadRequest, fmt.Sprintf(format, args...)}
}

func projectNotFound(key string) error {
	return &Error{http.StatusNotFound, fmt.Sprintf("project %s not found", key)}
}

func issueNotFound(key string, number int) error {
	return &Error{http.StatusNotFound, fmt.Sprintf("issue %s-%d not found", key, number)}
}

func duplicateProject(key string) error {
	return &Error{http.StatusConflict, fmt.Sprintf("project %s already exists", key)}
}

func staleIssue(current int) error {
	return &Error{http.StatusPreconditionFailed, fmt.Sprintf("the issue changed; its version is now %d", current)}
}
