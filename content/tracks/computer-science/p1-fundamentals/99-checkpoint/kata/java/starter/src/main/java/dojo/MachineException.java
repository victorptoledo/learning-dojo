package dojo;

/** The program did something the machine cannot do. */
public class MachineException extends RuntimeException {
    public MachineException(String message) {
        super(message);
    }
}
