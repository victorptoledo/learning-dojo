package dojo.webhooks;

import java.util.List;

/** Signs webhook bodies and checks signatures. See README.md. */
public final class Signature {

    public static final long TOLERANCE_SECONDS = 300;

    public enum Result { VALID, MALFORMED, STALE, BAD_SIGNATURE }

    private Signature() {}

    public static String sign(String secret, long timestamp, String body) {
        throw new UnsupportedOperationException("todo: write sign");
    }

    public static Result verify(String header, String body, List<String> secrets, long now) {
        throw new UnsupportedOperationException("todo: write verify");
    }
}
