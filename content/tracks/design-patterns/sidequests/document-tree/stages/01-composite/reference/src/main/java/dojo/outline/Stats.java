package dojo.outline;

import dojo.outline.Node.Code;
import dojo.outline.Node.Document;
import dojo.outline.Node.Image;
import dojo.outline.Node.Paragraph;
import dojo.outline.Node.Section;
import java.util.List;

/** Counts over a whole tree, computed with one exhaustive switch. See README.md. */
public record Stats(int words, int images, int sections, int depth) {

    public static Stats of(Node node) {
        return switch (node) {
            case Document d -> sum(d.children(), false);
            case Section s -> sum(s.children(), true);
            case Paragraph p -> new Stats(p.text().split("\\s+").length, 0, 0, 0);
            case Image i -> new Stats(0, 1, 0, 0);
            case Code c -> new Stats(0, 0, 0, 0);
        };
    }

    private static Stats sum(List<Node> children, boolean section) {
        int words = 0;
        int images = 0;
        int sections = 0;
        int depth = 0;
        for (Node child : children) {
            Stats stats = of(child);
            words += stats.words();
            images += stats.images();
            sections += stats.sections();
            depth = Math.max(depth, stats.depth());
        }
        return section ? new Stats(words, images, sections + 1, depth + 1) : new Stats(words, images, sections, depth);
    }
}
