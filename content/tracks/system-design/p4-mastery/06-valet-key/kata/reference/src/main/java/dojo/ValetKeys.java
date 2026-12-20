package dojo;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Clock;
import java.time.Duration;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/**
 * Issues and checks valet keys: signed URLs that let a client read or write one object directly
 * in storage, for a short time and up to a size, without the application in the data path.
 */
public final class ValetKeys {
    public static final Duration MAX_TTL = Duration.ofHours(1);
    private static final String PREFIX = "/objects/";
    private static final Pattern KEY = Pattern.compile("[A-Za-z0-9][A-Za-z0-9._/-]{0,255}");
    private static final Set<String> PARAMS = Set.of("perm", "exp", "max", "sig");

    private final byte[] secret;
    private final Clock clock;

    public ValetKeys(byte[] secret, Clock clock) {
        if (secret.length < 32) {
            throw new IllegalArgumentException("the secret needs at least 32 bytes");
        }
        this.secret = secret.clone();
        this.clock = clock;
    }

    public String issue(String objectKey, Permission permission, Duration ttl, long maxBytes) {
        if (!validKey(objectKey)) {
            throw new IllegalArgumentException("invalid object key: " + objectKey);
        }
        if (ttl.isNegative() || ttl.isZero() || ttl.compareTo(MAX_TTL) > 0) {
            throw new IllegalArgumentException("ttl must be positive and at most " + MAX_TTL);
        }
        if (maxBytes <= 0) {
            throw new IllegalArgumentException("maxBytes must be positive");
        }
        String perm = permission.name().toLowerCase(Locale.ROOT);
        long exp = clock.instant().plus(ttl).getEpochSecond();
        String max = Long.toString(maxBytes);
        return PREFIX + objectKey + "?perm=" + perm + "&exp=" + exp + "&max=" + max
                + "&sig=" + sign(objectKey, perm, Long.toString(exp), max);
    }

    public Check verify(String url, Permission needed, long contentLength) {
        int question = url.indexOf('?');
        if (!url.startsWith(PREFIX) || question < 0) {
            return Check.MALFORMED;
        }
        String objectKey = url.substring(PREFIX.length(), question);
        Map<String, String> params = new HashMap<>();
        for (String pair : url.substring(question + 1).split("&", -1)) {
            int eq = pair.indexOf('=');
            if (eq < 0 || params.put(pair.substring(0, eq), pair.substring(eq + 1)) != null) {
                return Check.MALFORMED;
            }
        }
        if (!params.keySet().equals(PARAMS) || !validKey(objectKey)) {
            return Check.MALFORMED;
        }
        String perm = params.get("perm");
        long exp;
        long max;
        try {
            exp = Long.parseLong(params.get("exp"));
            max = Long.parseLong(params.get("max"));
        } catch (NumberFormatException e) {
            return Check.MALFORMED;
        }
        if (!perm.equals("read") && !perm.equals("write")) {
            return Check.MALFORMED;
        }
        byte[] expected = sign(objectKey, perm, params.get("exp"), params.get("max")).getBytes(StandardCharsets.US_ASCII);
        byte[] given = params.get("sig").getBytes(StandardCharsets.US_ASCII);
        if (!MessageDigest.isEqual(expected, given)) {
            return Check.BAD_SIGNATURE;
        }
        if (clock.instant().getEpochSecond() >= exp) {
            return Check.EXPIRED;
        }
        if (!perm.equals(needed.name().toLowerCase(Locale.ROOT))) {
            return Check.WRONG_PERMISSION;
        }
        if (contentLength > max) {
            return Check.TOO_LARGE;
        }
        return Check.OK;
    }

    private static boolean validKey(String objectKey) {
        return KEY.matcher(objectKey).matches() && !objectKey.contains("..") && !objectKey.contains("//");
    }

    private String sign(String objectKey, String perm, String exp, String max) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret, "HmacSHA256"));
            byte[] digest = mac.doFinal((objectKey + "\n" + perm + "\n" + exp + "\n" + max).getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(digest);
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }
}
