package dojo;

/** The room says no. The message is for people. */
public class Refused extends RuntimeException {
    public Refused(String reason) {
        super(reason);
    }
}
