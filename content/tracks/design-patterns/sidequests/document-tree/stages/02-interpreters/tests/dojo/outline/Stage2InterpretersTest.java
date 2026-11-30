package dojo.outline;

import static dojo.outline.Docs.p;
import static dojo.outline.Docs.section;
import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.outline.Node.Code;
import dojo.outline.Node.Document;
import dojo.outline.Node.Image;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2InterpretersTest {

    @Test
    void theGuideRendersAsMarkdown() {
        assertEquals("""
                # User guide

                Welcome to the dojo.

                ## Install

                Download the release for your system.

                ### Windows

                ```powershell
                winget install dojo
                ```

                ![The installer](img/windows.png)

                ### Linux

                Unpack the archive and run it.

                ## Use

                Press S to open the sidequests of a track.
                """, Markdown.render(Docs.guide()));
    }

    @Test
    void headingsStopAtLevelSix() {
        Node deep = p("bottom");
        for (int level = 7; level >= 1; level--) {
            deep = section("L" + level, deep);
        }
        String markdown = Markdown.render(new Document("Deep", List.of(deep)));
        assertEquals(List.of("# Deep", "## L1", "### L2", "#### L3", "##### L4", "###### L5", "###### L6", "###### L7"),
                markdown.lines().filter(line -> line.startsWith("#")).toList());
    }

    @Test
    void codeKeepsItsLinesAndLosesOnlyTrailingBlankSpace() {
        Document doc = new Document("Code", List.of(new Code("", "a\n  b\n\n")));
        assertEquals("# Code\n\n```\na\n  b\n```\n", Markdown.render(doc));
    }

    @Test
    void anImageWithoutAltHasEmptyBrackets() {
        Document doc = new Document("Pics", List.of(new Image("x.png", null)));
        assertEquals("# Pics\n\n![](x.png)\n", Markdown.render(doc));
    }

    @Test
    void anEmptyDocumentIsItsTitle() {
        assertEquals("# Nothing\n", Markdown.render(new Document("Nothing", List.of())));
    }

    @Test
    void theTableOfContentsNumbersSectionsByPosition() {
        assertEquals(List.of(
                "1 Install",
                "  1.1 Windows",
                "  1.2 Linux",
                "2 Use"), Toc.of(Docs.guide()));
    }

    @Test
    void leavesBetweenSectionsDoNotTakeANumber() {
        Document doc = new Document("D", List.of(
                p("intro"),
                section("A", p("x"), section("A1"), p("y"), section("A2", section("A2a"))),
                new Image("i.png", "i"),
                section("B")));
        assertEquals(List.of("1 A", "  1.1 A1", "  1.2 A2", "    1.2.1 A2a", "2 B"), Toc.of(doc));
    }

    @Test
    void aDocumentWithoutSectionsHasAnEmptyTableOfContents() {
        assertEquals(List.of(), Toc.of(new Document("D", List.of(p("only text")))));
    }
}
