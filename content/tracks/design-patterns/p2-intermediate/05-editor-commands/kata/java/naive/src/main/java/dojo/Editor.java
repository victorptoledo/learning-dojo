package dojo;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;

/**
 * Naive: edits are commands now, but the editor still photographs the whole text before each
 * one and undoes by putting the photo back. The structure tests must catch it.
 */
public final class Editor {
    private final Document document = new Document();
    private final Deque<Command> done = new ArrayDeque<>();
    private final Deque<String> snapshots = new ArrayDeque<>();
    private final Deque<Command> undone = new ArrayDeque<>();

    public void run(Command command) {
        String before = document.text();
        command.execute(document);
        snapshots.push(before);
        done.push(command);
        undone.clear();
    }

    public void undo() {
        if (done.isEmpty()) {
            throw new IllegalStateException("nothing to undo");
        }
        document.replaceWith(snapshots.pop());
        undone.push(done.pop());
    }

    public void redo() {
        if (undone.isEmpty()) {
            throw new IllegalStateException("nothing to redo");
        }
        Command command = undone.pop();
        String before = document.text();
        command.execute(document);
        snapshots.push(before);
        done.push(command);
    }

    public String text() {
        return document.text();
    }

    public List<String> history() {
        return done.reversed().stream().map(Command::describe).toList();
    }
}
