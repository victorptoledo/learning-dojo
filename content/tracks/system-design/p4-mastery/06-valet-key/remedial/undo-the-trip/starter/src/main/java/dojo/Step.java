package dojo;

/** Something that can be done and taken back. */
public interface Step {
    String name();

    void run();

    void undo();
}
