package dojo.outline;

import static dojo.outline.Docs.p;
import static dojo.outline.Docs.section;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.outline.Node.Document;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage4BuilderTest {

    private static String state(Runnable call) {
        return assertThrows(IllegalStateException.class, call::run).getMessage();
    }

    @Test
    void theGuideCanBeWrittenTheWayItReads() {
        Document built = DocumentBuilder.titled("User guide")
                .paragraph("Welcome to the dojo.")
                .section("Install")
                    .paragraph("Download the release for your system.")
                    .section("Windows")
                        .code("powershell", "winget install dojo")
                        .image("img/windows.png", "The installer")
                    .end()
                    .section("Linux")
                        .paragraph("Unpack the archive and run it.")
                    .end()
                .end()
                .section("Use")
                    .paragraph("Press S to open the sidequests of a track.")
                .end()
                .build();
        assertEquals(Docs.guide(), built);
    }

    @Test
    void anEmptySectionAndAnEmptyDocumentAreFine() {
        assertEquals(new Document("D", List.of(section("Later"))),
                DocumentBuilder.titled("D").section("Later").end().build());
        assertEquals(new Document("D", List.of()), DocumentBuilder.titled("D").build());
    }

    @Test
    void endWithoutAnOpenSectionIsAMistake() {
        DocumentBuilder builder = DocumentBuilder.titled("D").section("A").end();
        assertEquals("no open section", state(builder::end));
    }

    @Test
    void buildingWithASectionStillOpenNamesTheInnermostOne() {
        DocumentBuilder builder = DocumentBuilder.titled("D").section("Outer").section("Inner").paragraph("x");
        assertEquals("open section: Inner", state(builder::build));
        builder.end();
        assertEquals("open section: Outer", state(builder::build));
        builder.end();
        assertEquals(new Document("D", List.of(section("Outer", section("Inner", p("x"))))), builder.build());
    }

    @Test
    void aBuilderIsUsedOnce() {
        DocumentBuilder builder = DocumentBuilder.titled("D").paragraph("x");
        builder.build();
        assertEquals("already built", state(builder::build));
        assertEquals("already built", state(() -> builder.paragraph("more")));
        assertEquals("already built", state(() -> builder.section("S")));
    }

    @Test
    void badContentIsRefusedWhereItIsWritten() {
        assertThrows(IllegalArgumentException.class, () -> DocumentBuilder.titled(" "));
        DocumentBuilder builder = DocumentBuilder.titled("D");
        assertThrows(IllegalArgumentException.class, () -> builder.section(""));
        assertThrows(IllegalArgumentException.class, () -> builder.paragraph(" "));
        assertThrows(IllegalArgumentException.class, () -> builder.image(null, "x"));
        assertEquals(new Document("D", List.of()), builder.build(), "a refused call left something behind");
    }

    @Test
    void theBuiltTreeWorksWithTheInterpreters() {
        Document doc = DocumentBuilder.titled("Notes").section("A").image("a.png", "").end().build();
        assertEquals(List.of("1 A"), Toc.of(doc));
        assertEquals("# Notes\n\n## A\n\n[image: a.png]\n", Markdown.render(Rewrite.altTextFallback(doc)));
    }
}
