package school

// app.go is the composition root: the only file that knows both the domain and the adapters.

import (
	"dojo/school/adapters"
	"dojo/school/domain"
	"dojo/school/legacy"
)

// EnrolmentService wires the real adapters.
func EnrolmentService(students *adapters.InMemoryStudents, enrolments *adapters.InMemoryEnrolments, gradebook *legacy.Gradebook) *domain.EnrolmentService {
	return domain.NewEnrolmentService(students, enrolments, adapters.NewGradebookTranscripts(gradebook), adapters.ConsoleNotifier{})
}
