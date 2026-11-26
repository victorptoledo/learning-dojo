// Package domain enrols students in courses. Everything lives here: the students, the
// enrolments, the gradebook and the mail, all package-level, so nothing can be replaced in a
// test.
package domain

import (
	"fmt"
	"strings"

	"dojo/school/legacy"
)

// StudentRow is what the school knows about a student.
type StudentRow struct {
	Name    string
	Credits int
}

var (
	// Students maps a student id to the student.
	Students = map[string]StudentRow{}
	// Enrolments maps a student id to course codes.
	Enrolments = map[string][]string{}
	// Gradebook is the registrar's gradebook.
	Gradebook = legacy.NewGradebook()
)

// Enrol enrols a student in a course, or says why not.
func Enrol(studentID, course string, capacity, minCredits int, prerequisite string) (string, error) {
	student, ok := Students[studentID]
	if !ok {
		return "", fmt.Errorf("unknown student: %s", studentID)
	}
	if student.Credits < minCredits {
		return fmt.Sprintf("refused: needs %d credits", minCredits), nil
	}
	if prerequisite != "" {
		passed := false
		for _, entry := range strings.Split(Gradebook.Transcript(studentID), ";") {
			parts := strings.Split(entry, ":")
			if len(parts) == 2 && strings.TrimSpace(parts[0]) == prerequisite && !strings.HasPrefix(strings.TrimSpace(parts[1]), "F") {
				passed = true
			}
		}
		if !passed {
			return "refused: needs " + prerequisite, nil
		}
	}
	mine := Enrolments[studentID]
	if len(mine) >= 5 {
		return "refused: too many courses", nil
	}
	for _, taken := range mine {
		if taken == course {
			return "refused: already enrolled", nil
		}
	}
	taken := 0
	for _, courses := range Enrolments {
		for _, c := range courses {
			if c == course {
				taken++
			}
		}
	}
	if taken >= capacity {
		return "refused: course full", nil
	}
	Enrolments[studentID] = append(mine, course)
	fmt.Printf("MAIL %s: enrolled in %s\n", student.Name, course)
	return "enrolled", nil
}
