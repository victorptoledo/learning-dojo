package dojo;

public class FeatureOffException extends RuntimeException {
    public FeatureOffException(String flag) {
        super("feature " + flag + " is off");
    }
}
