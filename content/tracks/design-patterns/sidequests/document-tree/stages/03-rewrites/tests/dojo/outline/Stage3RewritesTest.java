package dojo.outline;

import static dojo.outline.Docs.p;
import static dojo.outline.Docs.section;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

import dojo.outline.Node.Document;
import dojo.outline.Node.Image;
import dojo.outline.Node.Paragraph;
import dojo.outline.Node.Section;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage3RewritesTest {

    @Test
    void aRewriteThatChangesNothingReturnsTheSameTree() {
        Document guide = Docs.guide();
        assertSame(guide, Rewrite.map(guide, node -> node));
        assertSame(guide, Rewrite.filter(guide, node -> true));
        assertSame(guide, Rewrite.altTextFallback(guide));
        assertSame(guide, Rewrite.dropEmptySections(guide));
    }

    @Test
    void mapRebuildsOnlyThePathToWhatChanged() {
        Document guide = Docs.guide();
        Document shouted = (Document) Rewrite.map(guide, node -> node instanceof Paragraph para
                && para.text().startsWith("Unpack") ? new Paragraph(para.text().toUpperCase()) : node);

        Section install = (Section) guide.children().get(1);
        Section newInstall = (Section) shouted.children().get(1);
        assertSame(guide.children().get(0), shouted.children().get(0));
        assertSame(guide.children().get(2), shouted.children().get(2), "the Use section was rebuilt");
        assertSame(install.children().get(0), newInstall.children().get(0));
        assertSame(install.children().get(1), newInstall.children().get(1), "the Windows section was rebuilt");
        assertEquals(p("UNPACK THE ARCHIVE AND RUN IT."), ((Section) newInstall.children().get(2)).children().get(0));
        assertEquals(p("Unpack the archive and run it."),
                ((Section) install.children().get(2)).children().get(0), "the original changed");
    }

    @Test
    void mapRunsBottomUpSoParentsSeeTheirNewChildren() {
        List<String> seen = new ArrayList<>();
        Rewrite.map(Docs.guide(), node -> {
            switch (node) {
                case Section s -> seen.add("section " + s.title());
                case Document d -> seen.add("document");
                default -> { }
            }
            return node;
        });
        assertEquals(List.of("section Windows", "section Linux", "section Install", "section Use", "document"), seen);
    }

    @Test
    void imagesWithoutAltTextBecomeAParagraph() {
        Document doc = new Document("Pics", List.of(
                new Image("a.png", "A"),
                section("More", new Image("b.png", " "))));
        assertEquals(new Document("Pics", List.of(
                new Image("a.png", "A"),
                section("More", p("[image: b.png]")))), Rewrite.altTextFallback(doc));
    }

    @Test
    void filterRemovesWhateverFailsAndKeepsTheRoot() {
        Document without = Rewrite.filter(Docs.guide(), node -> !(node instanceof Image));
        assertEquals(0, Stats.of(without).images());
        assertEquals(Stats.of(Docs.guide()).words(), Stats.of(without).words());
    }

    @Test
    void sectionsLeftEmptyByTheirChildrenAreDroppedToo() {
        Document doc = new Document("D", List.of(
                section("Keep", p("text")),
                section("Outer", section("Inner"), section("Also empty")),
                section("Empty")));
        assertEquals(new Document("D", List.of(section("Keep", p("text")))), Rewrite.dropEmptySections(doc));
    }

    @Test
    void filterSharesTheSubtreesItKeepsUnchanged() {
        Document doc = new Document("D", List.of(section("Keep", p("text")), section("Gone")));
        Document dropped = Rewrite.dropEmptySections(doc);
        assertSame(doc.children().get(0), dropped.children().get(0));
    }
}
