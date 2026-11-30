package editor

import "fmt"

// Document is the receiver: the text the commands work on. It knows nothing about undo.
type Document struct {
	text string
}

// Insert puts fragment at position at.
func (d *Document) Insert(at int, fragment string) error {
	if at < 0 || at > len(d.text) {
		return fmt.Errorf("position %d: %w", at, ErrOutOfRange)
	}
	d.text = d.text[:at] + fragment + d.text[at:]
	return nil
}

// Delete removes length bytes at position at and returns them.
func (d *Document) Delete(at, length int) (string, error) {
	if at < 0 || length < 0 || at+length > len(d.text) {
		return "", fmt.Errorf("range %d+%d: %w", at, length, ErrOutOfRange)
	}
	removed := d.text[at : at+length]
	d.text = d.text[:at] + d.text[at+length:]
	return removed, nil
}

// Text is the current text.
func (d *Document) Text() string { return d.text }

// ReplaceWith replaces the whole text.
func (d *Document) ReplaceWith(text string) { d.text = text }
