package dojo;

import java.time.Clock;
import java.time.Duration;

/** Checks HMAC-SHA256 signatures on webhook requests. */
public class WebhookVerifier {
    private final byte[] secret;
    private final Clock clock;
    private final Duration tolerance;

    public WebhookVerifier(byte[] secret, Clock clock, Duration tolerance) {
        this.secret = secret.clone();
        this.clock = clock;
        this.tolerance = tolerance;
    }

    /** HMAC-SHA256 of {@code timestamp + "." + payload} (UTF-8), as 64 lowercase hex digits. */
    public String sign(long timestamp, String payload) {
        return ""; // Yours: javax.crypto.Mac with HmacSHA256.
    }

    public Verdict verify(String payload, String header) {
        return Verdict.VALID; // Yours: MALFORMED, then STALE, then FORGED or VALID.
    }
}
