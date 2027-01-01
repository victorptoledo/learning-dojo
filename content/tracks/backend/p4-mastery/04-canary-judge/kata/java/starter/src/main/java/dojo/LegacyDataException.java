package dojo;

/** The legacy record could not be translated; the message names the field. */
public class LegacyDataException extends RuntimeException {
    public LegacyDataException(String message) {
        super(message);
    }
}
