package editor_test

import (
	"errors"
	"go/ast"
	"os"
	"reflect"
	"slices"
	"strings"
	"testing"

	"dojo/editor"
)

// shout is a command the grader invents: your Editor must run it without knowing it.
type shout struct{ before string }

func (s *shout) Execute(document *editor.Document) error {
	s.before = document.Text()
	document.ReplaceWith(strings.ToUpper(s.before))
	return nil
}

func (s *shout) Undo(document *editor.Document) { document.ReplaceWith(s.before) }

func (s *shout) Describe() string { return "shout" }

func run(t *testing.T, e *editor.Editor, commands ...editor.Command) {
	t.Helper()
	for _, command := range commands {
		if err := e.Run(command); err != nil {
			t.Fatalf("Run(%s) failed: %v", command.Describe(), err)
		}
	}
}

func step(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}

func expect(t *testing.T, e interface {
	Text() string
	History() []string
}, text string, history ...string) {
	t.Helper()
	if e.Text() != text {
		t.Errorf("Text() = %q, want %q", e.Text(), text)
	}
	if history != nil && !slices.Equal(e.History(), history) {
		t.Errorf("History() = %q, want %q", e.History(), history)
	}
}

func TestTheOldAPIStillWorksAndGainsRedo(t *testing.T) {
	var e editor.TextEditor
	step(t, e.Insert(0, "one two"))
	step(t, e.ReplaceAll("o", "*"))
	step(t, e.Undo())
	expect(t, &e, "one two")
	step(t, e.Redo())
	expect(t, &e, "*ne tw*", "insert 7", "replace o->*")
	if err := e.Redo(); !errors.Is(err, editor.ErrNothingToRedo) {
		t.Errorf("got %v", err)
	}
}

func TestUndoAndRedoWalkTheHistoryBothWays(t *testing.T) {
	e := editor.NewEditor()
	run(t, e, editor.Insert{At: 0, Fragment: "abcdef"}, &editor.Delete{At: 1, Length: 2}, editor.Insert{At: 0, Fragment: ">"})
	expect(t, e, ">adef")
	step(t, e.Undo())
	step(t, e.Undo())
	expect(t, e, "abcdef", "insert 6")
	step(t, e.Redo())
	expect(t, e, "adef")
	step(t, e.Redo())
	expect(t, e, ">adef")
	if err := e.Redo(); !errors.Is(err, editor.ErrNothingToRedo) {
		t.Errorf("got %v", err)
	}
}

func TestANewCommandClearsTheRedoStack(t *testing.T) {
	e := editor.NewEditor()
	run(t, e, editor.Insert{At: 0, Fragment: "abc"})
	step(t, e.Undo())
	run(t, e, editor.Insert{At: 0, Fragment: "xyz"})
	if err := e.Redo(); !errors.Is(err, editor.ErrNothingToRedo) {
		t.Errorf("got %v", err)
	}
	expect(t, e, "xyz")
	step(t, e.Undo())
	expect(t, e, "")
	if err := e.Undo(); !errors.Is(err, editor.ErrNothingToUndo) {
		t.Errorf("got %v", err)
	}
}

func TestDeletePutsBackExactlyWhatItRemoved(t *testing.T) {
	e := editor.NewEditor()
	run(t, e, editor.Insert{At: 0, Fragment: "keep THIS keep"}, &editor.Delete{At: 5, Length: 5})
	expect(t, e, "keep keep")
	step(t, e.Undo())
	expect(t, e, "keep THIS keep")
}

func TestACommandThatFailsIsNotRecorded(t *testing.T) {
	e := editor.NewEditor()
	run(t, e, editor.Insert{At: 0, Fragment: "abc"})
	if err := e.Run(&editor.Delete{At: 1, Length: 9}); !errors.Is(err, editor.ErrOutOfRange) {
		t.Errorf("got %v", err)
	}
	if err := e.Run(editor.Insert{At: -1, Fragment: "x"}); !errors.Is(err, editor.ErrOutOfRange) {
		t.Errorf("got %v", err)
	}
	expect(t, e, "abc", "insert 3")
}

func TestTheEditorRunsCommandsItHasNeverHeardOf(t *testing.T) {
	e := editor.NewEditor()
	run(t, e, editor.Insert{At: 0, Fragment: "quiet"}, &shout{})
	expect(t, e, "QUIET", "insert 5", "shout")
	step(t, e.Undo())
	expect(t, e, "quiet")
}

func TestAMacroRunsAndUndoesAsOneStep(t *testing.T) {
	e := editor.NewEditor()
	run(t, e, editor.Insert{At: 0, Fragment: "draft"},
		editor.NewMacro("headline", editor.Insert{At: 0, Fragment: "# "}, &shout{}, editor.Insert{At: 7, Fragment: "!"}))
	expect(t, e, "# DRAFT!", "insert 5", "headline")
	step(t, e.Undo())
	expect(t, e, "draft")
	step(t, e.Redo())
	expect(t, e, "# DRAFT!")
}

func TestAMacroThatFailsHalfwayLeavesNoTrace(t *testing.T) {
	e := editor.NewEditor()
	run(t, e, editor.Insert{At: 0, Fragment: "abc"})
	broken := editor.NewMacro("broken", editor.Insert{At: 0, Fragment: "x"}, &shout{}, &editor.Delete{At: 10, Length: 1})
	if err := e.Run(broken); !errors.Is(err, editor.ErrOutOfRange) {
		t.Errorf("got %v", err)
	}
	expect(t, e, "abc", "insert 3")
}

func TestStructureCommandsUndoThemselvesAndTheEditorKeepsNoCopiesOfTheText(t *testing.T) {
	for name, command := range map[string]any{
		"Insert":      editor.Insert{},
		"*Delete":     &editor.Delete{},
		"*ReplaceAll": &editor.ReplaceAll{},
		"*Macro":      editor.NewMacro("m"),
	} {
		if _, ok := command.(editor.Command); !ok {
			t.Errorf("%s must implement Command", name)
		}
	}
	typ := reflect.TypeFor[editor.Editor]()
	for i := range typ.NumField() {
		field := typ.Field(i)
		if kind := field.Type.Kind(); kind == reflect.String || (kind == reflect.Slice || kind == reflect.Array) && field.Type.Elem().Kind() == reflect.String {
			t.Errorf("Editor must not keep text snapshots; found field %s", field.Name)
		}
	}
	file := source(t, "editor.go")
	branches := count(file, func(n ast.Node) bool {
		switch n.(type) {
		case *ast.TypeSwitchStmt, *ast.TypeAssertExpr, *ast.SwitchStmt:
			return true
		}
		return false
	})
	if branches > 0 {
		t.Errorf("Editor should only run, undo and redo commands: no switches or type assertions")
	}
	text, err := os.ReadFile("text_editor.go")
	if err != nil || strings.Contains(string(text), "snapshot") {
		t.Errorf("TextEditor should delegate to Editor")
	}
}
