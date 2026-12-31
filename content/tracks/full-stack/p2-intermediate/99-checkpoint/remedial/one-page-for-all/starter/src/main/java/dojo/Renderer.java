package dojo;

/** Builds the HTML of a page. The user is null when nobody is logged in. */
@FunctionalInterface
public interface Renderer {
    String render(String user);
}
