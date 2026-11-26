// Package adapters implements the domain's ports with real technology.
package adapters

import (
	"fmt"
	"slices"

	"dojo/school/domain"
)

// InMemoryStudents keeps students in a map.
type InMemoryStudents struct {
	byID map[string]domain.Student
}

// NewInMemoryStudents returns an empty repository.
func NewInMemoryStudents() *InMemoryStudents {
	return &InMemoryStudents{byID: map[string]domain.Student{}}
}

// Add stores a new student; an existing id is an error.
func (r *InMemoryStudents) Add(student domain.Student) error {
	if _, ok := r.byID[student.ID]; ok {
		return fmt.Errorf("student already exists: %s", student.ID)
	}
	r.byID[student.ID] = student
	return nil
}

// Find returns the student with this id.
func (r *InMemoryStudents) Find(id string) (domain.Student, bool) {
	student, ok := r.byID[id]
	return student, ok
}

// InMemoryEnrolments keeps each student's courses in a map.
type InMemoryEnrolments struct {
	byStudent map[string][]string
}

// NewInMemoryEnrolments returns an empty repository.
func NewInMemoryEnrolments() *InMemoryEnrolments {
	return &InMemoryEnrolments{byStudent: map[string][]string{}}
}

// CoursesOf returns a copy of the student's courses.
func (r *InMemoryEnrolments) CoursesOf(studentID string) []string {
	return slices.Clone(r.byStudent[studentID])
}

// CountIn counts the students taking the course.
func (r *InMemoryEnrolments) CountIn(course string) int {
	taken := 0
	for _, courses := range r.byStudent {
		if slices.Contains(courses, course) {
			taken++
		}
	}
	return taken
}

// Add enrols the student in the course.
func (r *InMemoryEnrolments) Add(studentID, course string) {
	r.byStudent[studentID] = append(r.byStudent[studentID], course)
}
