package adapters

import (
	"strings"

	"dojo/school/domain"
	"dojo/school/legacy"
)

// GradebookTranscripts is the anti-corruption layer: it turns the gradebook's strings into
// grades, skipping what is broken.
type GradebookTranscripts struct {
	gradebook *legacy.Gradebook
}

// NewGradebookTranscripts reads transcripts from the gradebook.
func NewGradebookTranscripts(gradebook *legacy.Gradebook) GradebookTranscripts {
	return GradebookTranscripts{gradebook: gradebook}
}

// Of returns the student's grades.
func (t GradebookTranscripts) Of(studentID string) []domain.Grade {
	var grades []domain.Grade
	for _, entry := range strings.Split(t.gradebook.Transcript(studentID), ";") {
		parts := strings.Split(entry, ":")
		if len(parts) != 2 || strings.TrimSpace(parts[0]) == "" {
			continue
		}
		if value, ok := points(strings.TrimSpace(parts[1])); ok {
			grades = append(grades, domain.Grade{Course: strings.TrimSpace(parts[0]), Points: value})
		}
	}
	return grades
}

var base = map[byte]float64{'A': 4.0, 'B': 3.0, 'C': 2.0, 'D': 1.0, 'F': 0.0}

// points reads A to F, with an optional + or - worth 0.3; A+ stays 4.0 and F is always 0.0.
func points(letter string) (float64, bool) {
	if len(letter) < 1 || len(letter) > 2 {
		return 0, false
	}
	value, ok := base[letter[0]]
	if !ok {
		return 0, false
	}
	if len(letter) == 1 {
		return value, true
	}
	switch {
	case letter[1] != '+' && letter[1] != '-':
		return 0, false
	case value == 0:
		return 0, true
	case letter[1] == '+':
		return min(4.0, value+0.3), true
	default:
		return value - 0.3, true
	}
}
