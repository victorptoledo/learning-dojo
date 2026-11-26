// Package legacy is the registrar's gradebook library, from 2006. Do not change it: other
// systems use it.
package legacy

// Gradebook keeps one transcript string per student, such as "MATH101:B+;PHYS201:C", or ""
// when the student has no grades. Old rows may hold empty or broken entries.
type Gradebook struct {
	rows map[string]string
}

// NewGradebook returns an empty gradebook.
func NewGradebook() *Gradebook { return &Gradebook{rows: map[string]string{}} }

// Put stores a student's transcript.
func (g *Gradebook) Put(studentID, transcript string) { g.rows[studentID] = transcript }

// Transcript returns a student's transcript, or "".
func (g *Gradebook) Transcript(studentID string) string { return g.rows[studentID] }
