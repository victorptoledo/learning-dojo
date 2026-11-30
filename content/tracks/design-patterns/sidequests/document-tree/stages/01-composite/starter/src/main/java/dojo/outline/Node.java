package dojo.outline;

import java.util.List;

/** A document as a tree: containers (document, section) and leaves (paragraph, image, code). See README.md. */
public sealed interface Node {

    // todo: give each record a compact constructor that enforces the rules of the README

    record Document(String title, List<Node> children) implements Node {}

    record Section(String title, List<Node> children) implements Node {}

    record Paragraph(String text) implements Node {}

    record Image(String src, String alt) implements Node {}

    record Code(String language, String code) implements Node {}
}
