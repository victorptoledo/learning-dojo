package editor

// Editor is naive: edits are commands now, but it still photographs the whole text before
// each one and undoes by putting the photo back. The structure tests must catch it.
type Editor struct {
	document  Document
	done      []Command
	snapshots []string
	undone    []Command
}

// NewEditor is an editor on an empty document.
func NewEditor() *Editor { return &Editor{} }

// Run executes command and records it with a snapshot of the text before.
func (e *Editor) Run(command Command) error {
	before := e.document.Text()
	if err := command.Execute(&e.document); err != nil {
		return err
	}
	e.snapshots = append(e.snapshots, before)
	e.done = append(e.done, command)
	e.undone = nil
	return nil
}

// Undo puts the last snapshot back.
func (e *Editor) Undo() error {
	if len(e.done) == 0 {
		return ErrNothingToUndo
	}
	e.document.ReplaceWith(e.snapshots[len(e.snapshots)-1])
	e.snapshots = e.snapshots[:len(e.snapshots)-1]
	e.undone = append(e.undone, e.done[len(e.done)-1])
	e.done = e.done[:len(e.done)-1]
	return nil
}

// Redo runs the last undone command again.
func (e *Editor) Redo() error {
	if len(e.undone) == 0 {
		return ErrNothingToRedo
	}
	command := e.undone[len(e.undone)-1]
	e.undone = e.undone[:len(e.undone)-1]
	before := e.document.Text()
	if err := command.Execute(&e.document); err != nil {
		return err
	}
	e.snapshots = append(e.snapshots, before)
	e.done = append(e.done, command)
	return nil
}

// Text is the current text.
func (e *Editor) Text() string { return e.document.Text() }

// History describes the commands in effect, oldest first.
func (e *Editor) History() []string {
	history := make([]string, 0, len(e.done))
	for _, command := range e.done {
		history = append(history, command.Describe())
	}
	return history
}
