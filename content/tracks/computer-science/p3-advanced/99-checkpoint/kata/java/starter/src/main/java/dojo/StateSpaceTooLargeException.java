package dojo;

/** The exploration reached more states than it was allowed to visit. */
public class StateSpaceTooLargeException extends RuntimeException {
    public StateSpaceTooLargeException(int maxStates) {
        super("more than " + maxStates + " states");
    }
}
