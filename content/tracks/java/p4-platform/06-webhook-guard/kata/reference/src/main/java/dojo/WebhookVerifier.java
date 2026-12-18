package dojo;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Clock;
import java.time.Duration;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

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
        return HexFormat.of().formatHex(hmac(timestamp, payload));
    }

    public Verdict verify(String payload, String header) {
        SignatureHeader parsed;
        try {
            parsed = SignatureHeader.parse(header);
        } catch (IllegalArgumentException e) {
            return Verdict.MALFORMED;
        }
        long age = Math.abs(clock.instant().getEpochSecond() - parsed.timestamp());
        if (age > tolerance.toSeconds()) {
            return Verdict.STALE;
        }
        byte[] expected = hmac(parsed.timestamp(), payload);
        for (String signature : parsed.signatures()) {
            if (MessageDigest.isEqual(expected, HexFormat.of().parseHex(signature))) {
                return Verdict.VALID;
            }
        }
        return Verdict.FORGED;
    }

    private byte[] hmac(long timestamp, String payload) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret, "HmacSHA256"));
            return mac.doFinal((timestamp + "." + payload).getBytes(StandardCharsets.UTF_8));
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException("every JDK has HmacSHA256", e);
        }
    }
}
