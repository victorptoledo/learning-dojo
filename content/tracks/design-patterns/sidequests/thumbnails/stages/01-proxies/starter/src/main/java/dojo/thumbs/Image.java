package dojo.thumbs;

/** An image as the store keeps it: its format and its size in pixels. */
public record Image(String format, int width, int height) {
}
