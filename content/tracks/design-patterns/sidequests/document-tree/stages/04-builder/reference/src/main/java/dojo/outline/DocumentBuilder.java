package dojo.outline;

import dojo.outline.Node.Code;
import dojo.outline.Node.Document;
import dojo.outline.Node.Image;
import dojo.outline.Node.Paragraph;
import dojo.outline.Node.Section;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;

/** Builds a document top to bottom, the way it reads. See README.md. */
public final class DocumentBuilder {

    private record Open(String title, List<Node> children) {}

    private final String title;
    private final List<Node> top = new ArrayList<>();
    private final Deque<Open> open = new ArrayDeque<>();
    private boolean built;

    private DocumentBuilder(String title) {
        this.title = title;
    }

    public static DocumentBuilder titled(String title) {
        new Document(title, List.of()); // the title is checked at once
        return new DocumentBuilder(title);
    }

    public DocumentBuilder section(String sectionTitle) {
        usable();
        new Section(sectionTitle, List.of());
        open.push(new Open(sectionTitle, new ArrayList<>()));
        return this;
    }

    public DocumentBuilder end() {
        usable();
        if (open.isEmpty()) {
            throw new IllegalStateException("no open section");
        }
        Open closing = open.pop();
        add(new Section(closing.title(), closing.children()));
        return this;
    }

    public DocumentBuilder paragraph(String text) {
        return add(new Paragraph(text));
    }

    public DocumentBuilder image(String src, String alt) {
        return add(new Image(src, alt));
    }

    public DocumentBuilder code(String language, String code) {
        return add(new Code(language, code));
    }

    public Document build() {
        usable();
        if (!open.isEmpty()) {
            throw new IllegalStateException("open section: " + open.peek().title().strip());
        }
        built = true;
        return new Document(title, top);
    }

    private DocumentBuilder add(Node node) {
        usable();
        (open.isEmpty() ? top : open.peek().children()).add(node);
        return this;
    }

    private void usable() {
        if (built) {
            throw new IllegalStateException("already built");
        }
    }
}
