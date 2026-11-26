package domain

import (
	"fmt"
	"slices"
)

// MaxCourses is how many courses a student may take at once.
const MaxCourses = 5

// Requirement is a rule an applicant must meet, and the reason given when they do not.
type Requirement struct {
	Rule   Specification[Applicant]
	Reason string
}

// HasCredits is met by applicants with at least minimum credits.
func HasCredits(minimum int) Specification[Applicant] {
	return func(a Applicant) bool { return a.Student.Credits >= minimum }
}

// Passed is met by applicants with a grade better than F in the course.
func Passed(course string) Specification[Applicant] {
	return func(a Applicant) bool {
		return slices.ContainsFunc(a.Transcript, func(g Grade) bool { return g.Course == course && g.Points > 0 })
	}
}

// TakingFewerThan is met by applicants enrolled in fewer than n courses.
func TakingFewerThan(n int) Specification[Applicant] {
	return func(a Applicant) bool { return len(a.Enrolments) < n }
}

// EnrolledIn is met by applicants already enrolled in the course.
func EnrolledIn(course string) Specification[Applicant] {
	return func(a Applicant) bool { return slices.Contains(a.Enrolments, course) }
}

// ForCourse lists the requirements of a course, in the order their reasons are reported.
func ForCourse(course Course) []Requirement {
	requirements := []Requirement{{HasCredits(course.MinCredits), fmt.Sprintf("needs %d credits", course.MinCredits)}}
	if course.Prerequisite != "" {
		requirements = append(requirements, Requirement{Passed(course.Prerequisite), "needs " + course.Prerequisite})
	}
	return append(requirements,
		Requirement{TakingFewerThan(MaxCourses), "too many courses"},
		Requirement{EnrolledIn(course.Code).Not(), "already enrolled"},
	)
}
