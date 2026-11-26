package domain

// Students is a driven port: where students are kept.
type Students interface {
	Find(id string) (Student, bool)
}

// Enrolments is a driven port: who takes which course.
type Enrolments interface {
	CoursesOf(studentID string) []string
	CountIn(course string) int
	Add(studentID, course string)
}

// Transcripts is a driven port: a student's grades, in the domain's terms.
type Transcripts interface {
	Of(studentID string) []Grade
}

// TranscriptsFunc lets a plain function be Transcripts.
type TranscriptsFunc func(studentID string) []Grade

// Of calls f.
func (f TranscriptsFunc) Of(studentID string) []Grade { return f(studentID) }

// Notifier is a driven port: tells a student something.
type Notifier interface {
	Send(student Student, message string)
}

// NotifierFunc lets a plain function be a Notifier.
type NotifierFunc func(student Student, message string)

// Send calls f.
func (f NotifierFunc) Send(student Student, message string) { f(student, message) }
