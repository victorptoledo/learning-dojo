// These tests describe the design you are refactoring towards, so they do not compile until
// the ports and adapters exist (see README.md). Start with the model and the ports.
package school_test

import (
	"slices"
	"testing"

	"dojo/school"
	"dojo/school/adapters"
	"dojo/school/domain"
	"dojo/school/legacy"
)

func TestAStudentWithTheCreditsAndThePrerequisiteIsEnrolled(t *testing.T) {
	students, enrolments, gradebook := adapters.NewInMemoryStudents(), adapters.NewInMemoryEnrolments(), legacy.NewGradebook()
	service := school.EnrolmentService(students, enrolments, gradebook)
	_ = students.Add(domain.Student{ID: "s1", Name: "Ana", Credits: 30})
	gradebook.Put("s1", "MATH101:B+")

	course, _ := domain.NewCourse("MATH201", 30, 20, "MATH101")
	if got, err := service.Enrol("s1", course); got != "enrolled" || err != nil {
		t.Fatalf("got %q, %v", got, err)
	}
	if got := enrolments.CoursesOf("s1"); !slices.Equal(got, []string{"MATH201"}) {
		t.Errorf("enrolments: %v", got)
	}
}

func TestAFailedPrerequisiteIsRefused(t *testing.T) {
	students, gradebook := adapters.NewInMemoryStudents(), legacy.NewGradebook()
	service := school.EnrolmentService(students, adapters.NewInMemoryEnrolments(), gradebook)
	_ = students.Add(domain.Student{ID: "s2", Name: "Bo", Credits: 30})
	gradebook.Put("s2", "MATH101:F")

	course, _ := domain.NewCourse("MATH201", 30, 20, "MATH101")
	if got, _ := service.Enrol("s2", course); got != "refused: needs MATH101" {
		t.Errorf("got %q", got)
	}
}
