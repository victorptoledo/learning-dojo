package tracker_test

import (
	"testing"

	"dojo/tracker"
)

func TestAnIssueIsCreatedInAProject(t *testing.T) {
	handler := tracker.NewHandler(tracker.NewTracker())
	send(t, handler, "POST", "/projects", `{"key": "VIS", "name": "Visible"}`).wantStatus(201)
	send(t, handler, "POST", "/projects/VIS/issues", `{"title": "hello"}`).wantStatus(201).want("VIS-1", "key")
}
