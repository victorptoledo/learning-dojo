package dojo.outline;

import dojo.outline.Node.Document;
import dojo.outline.Node.Section;
import java.util.ArrayList;
import java.util.List;

/** The numbered table of contents of a document. See README.md. */
public final class Toc {

    private Toc() {}

    public static List<String> of(Document document) {
        List<String> lines = new ArrayList<>();
        walk(document.children(), "", 0, lines);
        return List.copyOf(lines);
    }

    private static void walk(List<Node> children, String prefix, int depth, List<String> lines) {
        int number = 0;
        for (Node child : children) {
            if (child instanceof Section section) {
                number++;
                String label = prefix + number;
                lines.add("  ".repeat(depth) + label + " " + section.title());
                walk(section.children(), label + ".", depth + 1, lines);
            }
        }
    }
}
