package domain

import "fmt"

// EnrolmentService is the use case: it gathers what the rules need, runs them and records the
// enrolment.
type EnrolmentService struct {
	students    Students
	enrolments  Enrolments
	transcripts Transcripts
	notifier    Notifier
}

// NewEnrolmentService builds the use case on its four ports.
func NewEnrolmentService(students Students, enrolments Enrolments, transcripts Transcripts, notifier Notifier) *EnrolmentService {
	return &EnrolmentService{students: students, enrolments: enrolments, transcripts: transcripts, notifier: notifier}
}

// Enrol enrols a student in a course and answers "enrolled", or "refused: <reason>".
func (s *EnrolmentService) Enrol(studentID string, course Course) (string, error) {
	student, ok := s.students.Find(studentID)
	if !ok {
		return "", fmt.Errorf("%w: %s", ErrUnknownStudent, studentID)
	}
	applicant := Applicant{Student: student, Transcript: s.transcripts.Of(studentID), Enrolments: s.enrolments.CoursesOf(studentID)}
	for _, requirement := range ForCourse(course) {
		if !requirement.Rule.IsSatisfiedBy(applicant) {
			return "refused: " + requirement.Reason, nil
		}
	}
	if s.enrolments.CountIn(course.Code) >= course.Capacity {
		return "refused: course full", nil
	}
	s.enrolments.Add(studentID, course.Code)
	s.notifier.Send(student, "enrolled in "+course.Code)
	return "enrolled", nil
}
