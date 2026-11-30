package dojo.outline;

import dojo.outline.Node.Code;
import dojo.outline.Node.Document;
import dojo.outline.Node.Image;
import dojo.outline.Node.Paragraph;
import dojo.outline.Node.Section;
import java.util.ArrayList;
import java.util.List;

/** Renders a document as Markdown. See README.md. */
public final class Markdown {

    private Markdown() {}

    public static String render(Document document) {
        List<String> blocks = new ArrayList<>();
        blocks.add("# " + document.title());
        document.children().forEach(child -> blocks(child, 2, blocks));
        return String.join("\n\n", blocks) + "\n";
    }

    private static void blocks(Node node, int level, List<String> out) {
        switch (node) {
            case Section s -> {
                out.add("#".repeat(Math.min(level, 6)) + " " + s.title());
                s.children().forEach(child -> blocks(child, level + 1, out));
            }
            case Paragraph p -> out.add(p.text());
            case Image i -> out.add("![" + i.alt() + "](" + i.src() + ")");
            case Code c -> out.add("```" + c.language() + "\n" + c.code().stripTrailing() + "\n```");
            case Document d -> throw new IllegalArgumentException("a document cannot be nested");
        }
    }
}
