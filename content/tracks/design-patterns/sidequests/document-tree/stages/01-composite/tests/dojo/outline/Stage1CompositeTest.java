package dojo.outline;

import static dojo.outline.Docs.p;
import static dojo.outline.Docs.section;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.outline.Node.Code;
import dojo.outline.Node.Document;
import dojo.outline.Node.Image;
import dojo.outline.Node.Paragraph;
import dojo.outline.Node.Section;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage1CompositeTest {

    private static String message(Runnable build) {
        return assertThrows(IllegalArgumentException.class, build::run).getMessage();
    }

    @Test
    void theStatsOfTheGuideCountTheWholeTree() {
        assertEquals(new Stats(25, 1, 4, 2), Stats.of(Docs.guide()));
    }

    @Test
    void anyNodeHasStats() {
        assertEquals(new Stats(3, 0, 0, 0), Stats.of(p("one  two\tthree")));
        assertEquals(new Stats(0, 1, 0, 0), Stats.of(new Image("a.png", "A")));
        assertEquals(new Stats(0, 0, 0, 0), Stats.of(new Code("", "x = 1")));
        assertEquals(new Stats(0, 0, 1, 1), Stats.of(section("Empty")));
        assertEquals(new Stats(0, 0, 0, 0), Stats.of(new Document("Blank", List.of())));
    }

    @Test
    void textIsStrippedAndMissingOptionalPartsBecomeEmpty() {
        assertEquals("Intro", new Section("  Intro ", List.of()).title());
        assertEquals("Hello", new Paragraph(" Hello\n").text());
        assertEquals("", new Image("a.png", null).alt());
        assertEquals("", new Code(null, "x").language());
    }

    @Test
    void childrenAreCopiedSoTheTreeCannotChangeBehindItsBack() {
        List<Node> children = new ArrayList<>(List.of(p("one")));
        Section section = new Section("S", children);
        children.add(p("two"));
        assertEquals(1, section.children().size());
        assertThrows(UnsupportedOperationException.class, () -> section.children().add(p("three")));
    }

    @Test
    void brokenNodesAreRefusedWithAReason() {
        assertEquals("blank title", message(() -> new Document(" ", List.of())));
        assertEquals("blank title", message(() -> new Section(null, List.of())));
        assertEquals("empty paragraph", message(() -> new Paragraph("  ")));
        assertEquals("empty paragraph", message(() -> new Paragraph(null)));
        assertEquals("image without src", message(() -> new Image("", "alt")));
        assertEquals("code without text", message(() -> new Code("java", null)));
        assertEquals("missing child", message(() -> new Section("S", null)));
        assertEquals("missing child", message(() -> new Section("S", Arrays.asList(p("a"), null))));
        assertEquals("a document cannot be nested",
                message(() -> new Section("S", List.of(new Document("Inner", List.of())))));
    }

    @Test
    void recordsCompareByValue() {
        assertEquals(Docs.guide(), Docs.guide());
        assertEquals(Docs.guide().hashCode(), Docs.guide().hashCode());
    }
}
