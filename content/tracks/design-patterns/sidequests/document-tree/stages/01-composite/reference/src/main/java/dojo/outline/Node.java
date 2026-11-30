package dojo.outline;

import java.util.List;

/** A document as a tree: containers (document, section) and leaves (paragraph, image, code). See README.md. */
public sealed interface Node {

    record Document(String title, List<Node> children) implements Node {
        public Document {
            title = checkTitle(title);
            children = checkChildren(children);
        }
    }

    record Section(String title, List<Node> children) implements Node {
        public Section {
            title = checkTitle(title);
            children = checkChildren(children);
        }
    }

    record Paragraph(String text) implements Node {
        public Paragraph {
            if (text == null || text.isBlank()) {
                throw new IllegalArgumentException("empty paragraph");
            }
            text = text.strip();
        }
    }

    record Image(String src, String alt) implements Node {
        public Image {
            if (src == null || src.isBlank()) {
                throw new IllegalArgumentException("image without src");
            }
            alt = alt == null ? "" : alt.strip();
        }
    }

    record Code(String language, String code) implements Node {
        public Code {
            if (code == null) {
                throw new IllegalArgumentException("code without text");
            }
            language = language == null ? "" : language.strip();
        }
    }

    private static String checkTitle(String title) {
        if (title == null || title.isBlank()) {
            throw new IllegalArgumentException("blank title");
        }
        return title.strip();
    }

    private static List<Node> checkChildren(List<Node> children) {
        if (children == null || children.stream().anyMatch(child -> child == null)) {
            throw new IllegalArgumentException("missing child");
        }
        if (children.stream().anyMatch(child -> child instanceof Document)) {
            throw new IllegalArgumentException("a document cannot be nested");
        }
        return List.copyOf(children);
    }
}
