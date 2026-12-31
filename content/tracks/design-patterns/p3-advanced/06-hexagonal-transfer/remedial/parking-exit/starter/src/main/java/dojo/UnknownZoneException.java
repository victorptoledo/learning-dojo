package dojo;

public class UnknownZoneException extends RuntimeException {
    public UnknownZoneException(String zone) {
        super(zone);
    }
}
