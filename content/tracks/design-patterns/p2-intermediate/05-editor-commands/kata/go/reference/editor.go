package editor

// Editor is the invoker: it runs commands and keeps the undo and redo stacks. It never copies
// the text.
type Editor struct {
	document Document
	done     []Command
	undone   []Command
}

// NewEditor is an editor on an empty document.
func NewEditor() *Editor { return &Editor{} }

// Run executes command and, only if it succeeds, records it and clears the redo stack.
func (e *Editor) Run(command Command) error {
	if err := command.Execute(&e.document); err != nil {
		return err
	}
	e.done = append(e.done, command)
	e.undone = nil
	return nil
}

// Undo undoes the last command in effect.
func (e *Editor) Undo() error {
	if len(e.done) == 0 {
		return ErrNothingToUndo
	}
	command := e.done[len(e.done)-1]
	e.done = e.done[:len(e.done)-1]
	command.Undo(&e.document)
	e.undone = append(e.undone, command)
	return nil
}

// Redo runs the last undone command again.
func (e *Editor) Redo() error {
	if len(e.undone) == 0 {
		return ErrNothingToRedo
	}
	command := e.undone[len(e.undone)-1]
	e.undone = e.undone[:len(e.undone)-1]
	if err := command.Execute(&e.document); err != nil {
		return err
	}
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
