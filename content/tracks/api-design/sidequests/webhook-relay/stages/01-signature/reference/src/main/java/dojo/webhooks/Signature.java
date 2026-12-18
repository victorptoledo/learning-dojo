package dojo.webhooks;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Signs webhook bodies and checks signatures. See README.md. */
public final class Signature {

    public static final long TOLERANCE_SECONDS = 300;

    public enum Result { VALID, MALFORMED, STALE, BAD_SIGNATURE }

    private Signature() {}

    public static String sign(String secret, long timestamp, String body) {
        return "t=" + timestamp + ",v1=" + HexFormat.of().formatHex(mac(secret, timestamp, body));
    }

    public static Result verify(String header, String body, List<String> secrets, long now) {
        if (header == null) {
            return Result.MALFORMED;
        }
        Long timestamp = null;
        List<byte[]> signatures = new ArrayList<>();
        for (String part : header.split(",")) {
            int eq = part.indexOf('=');
            if (eq < 0) {
                return Result.MALFORMED;
            }
            String key = part.substring(0, eq).trim();
            String value = part.substring(eq + 1).trim();
            if (key.equals("t")) {
                if (timestamp != null || !value.matches("\\d{1,18}")) {
                    return Result.MALFORMED;
                }
                timestamp = Long.parseLong(value);
            } else if (key.equals("v1")) {
                if (!value.matches("[0-9a-f]{64}")) {
                    return Result.MALFORMED;
                }
                signatures.add(HexFormat.of().parseHex(value));
            }
        }
        if (timestamp == null || signatures.isEmpty()) {
            return Result.MALFORMED;
        }
        if (Math.abs(now - timestamp) > TOLERANCE_SECONDS) {
            return Result.STALE;
        }
        for (String secret : secrets) {
            byte[] expected = mac(secret, timestamp, body);
            for (byte[] candidate : signatures) {
                if (MessageDigest.isEqual(expected, candidate)) {
                    return Result.VALID;
                }
            }
        }
        return Result.BAD_SIGNATURE;
    }

    private static byte[] mac(String secret, long timestamp, String body) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            return mac.doFinal((timestamp + "." + body).getBytes(StandardCharsets.UTF_8));
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }
}
