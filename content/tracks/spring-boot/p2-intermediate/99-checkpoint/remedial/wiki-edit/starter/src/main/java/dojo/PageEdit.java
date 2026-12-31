package dojo;

/** The new text, and the version of the page that the person was looking at. */
public record PageEdit(String text, long version) {}
