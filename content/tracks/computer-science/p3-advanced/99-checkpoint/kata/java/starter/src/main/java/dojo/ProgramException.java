package dojo;

/** A thread did something the machine forbids, such as releasing a lock it does not hold. */
public class ProgramException extends RuntimeException {
    public ProgramException(String message) {
        super(message);
    }
}
