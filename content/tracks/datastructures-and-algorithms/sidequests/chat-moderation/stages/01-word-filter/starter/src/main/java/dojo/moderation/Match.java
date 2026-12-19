package dojo.moderation;

/** One occurrence of a banned word: where it starts in the text and which word it is. */
public record Match(int start, String word) {}
