// Package domain is the enrolment use case: its model, its rules and the ports it needs.
package domain

import (
	"errors"
	"fmt"
	"strings"
)

// ErrInvalidCourse is wrapped by every error NewCourse returns.
var ErrInvalidCourse = errors.New("invalid course")

// ErrUnknownStudent is wrapped by the error Enrol returns for a student nobody knows.
var ErrUnknownStudent = errors.New("unknown student")

// Student is someone who may enrol.
type Student struct {
	ID      string
	Name    string
	Credits int
}

// Course is a course offering; Prerequisite is a course code, or "" when there is none.
type Course struct {
	Code         string
	Capacity     int
	MinCredits   int
	Prerequisite string
}

// NewCourse returns a valid course.
func NewCourse(code string, capacity, minCredits int, prerequisite string) (Course, error) {
	switch {
	case strings.TrimSpace(code) == "":
		return Course{}, fmt.Errorf("%w: code is required", ErrInvalidCourse)
	case capacity < 1:
		return Course{}, fmt.Errorf("%w: capacity must be at least 1", ErrInvalidCourse)
	case minCredits < 0:
		return Course{}, fmt.Errorf("%w: credits cannot be negative", ErrInvalidCourse)
	}
	return Course{Code: code, Capacity: capacity, MinCredits: minCredits, Prerequisite: prerequisite}, nil
}

// Grade is one line of a transcript, in grade points: A is 4.0, F is 0.0.
type Grade struct {
	Course string
	Points float64
}

// Applicant is what the enrolment rules look at: the student, their grades and their current
// courses.
type Applicant struct {
	Student    Student
	Transcript []Grade
	Enrolments []string
}
