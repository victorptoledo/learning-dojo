package dojo.outline;

import dojo.outline.Node.Code;
import dojo.outline.Node.Document;
import dojo.outline.Node.Image;
import dojo.outline.Node.Paragraph;
import dojo.outline.Node.Section;
import java.util.List;

/** The sample documents every stage's tests use. */
final class Docs {

    private Docs() {}

    static Section section(String title, Node... children) {
        return new Section(title, List.of(children));
    }

    static Paragraph p(String text) {
        return new Paragraph(text);
    }

    /** A user guide two sections deep, with an image and a code block. */
    static Document guide() {
        return new Document("User guide", List.of(
                p("Welcome to the dojo."),
                section("Install",
                        p("Download the release for your system."),
                        section("Windows",
                                new Code("powershell", "winget install dojo"),
                                new Image("img/windows.png", "The installer")),
                        section("Linux", p("Unpack the archive and run it."))),
                section("Use", p("Press S to open the sidequests of a track."))));
    }
}
