package dojo.outline;

import dojo.outline.Node.Document;
import dojo.outline.Node.Image;
import dojo.outline.Node.Paragraph;
import dojo.outline.Node.Section;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import java.util.function.UnaryOperator;

/** Immutable rewrites of a tree that share every subtree they do not change. See README.md. */
public final class Rewrite {

    private Rewrite() {}

    public static Node map(Node node, UnaryOperator<Node> change) {
        Node rebuilt = switch (node) {
            case Document d -> {
                List<Node> children = mapAll(d.children(), change);
                yield children == d.children() ? d : new Document(d.title(), children);
            }
            case Section s -> {
                List<Node> children = mapAll(s.children(), change);
                yield children == s.children() ? s : new Section(s.title(), children);
            }
            default -> node;
        };
        return change.apply(rebuilt);
    }

    public static Document filter(Document document, Predicate<Node> keep) {
        List<Node> children = filterAll(document.children(), keep);
        return children == document.children() ? document : new Document(document.title(), children);
    }

    public static Document altTextFallback(Document document) {
        return (Document) map(document, node -> node instanceof Image image && image.alt().isEmpty()
                ? new Paragraph("[image: " + image.src() + "]")
                : node);
    }

    public static Document dropEmptySections(Document document) {
        return filter(document, node -> !(node instanceof Section section && section.children().isEmpty()));
    }

    /** The same list when no child changed, so unchanged parents are not rebuilt. */
    private static List<Node> mapAll(List<Node> children, UnaryOperator<Node> change) {
        List<Node> mapped = new ArrayList<>(children.size());
        boolean changed = false;
        for (Node child : children) {
            Node result = map(child, change);
            changed |= result != child;
            mapped.add(result);
        }
        return changed ? mapped : children;
    }

    private static List<Node> filterAll(List<Node> children, Predicate<Node> keep) {
        List<Node> kept = new ArrayList<>(children.size());
        boolean changed = false;
        for (Node child : children) {
            Node result = child;
            if (child instanceof Section section) {
                List<Node> inner = filterAll(section.children(), keep);
                result = inner == section.children() ? section : new Section(section.title(), inner);
            }
            if (keep.test(result)) {
                changed |= result != child;
                kept.add(result);
            } else {
                changed = true;
            }
        }
        return changed ? kept : children;
    }
}
