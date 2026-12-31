package dojo;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Clock;
import java.time.Instant;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** The six digits of an authenticator app. */
public class Totp {
    private static final int SECONDS = 30;

    private final byte[] secret;
    private final Clock clock;
    private long lastUsed = Long.MIN_VALUE;

    public Totp(byte[] secret, Clock clock) {
        this.secret = secret.clone();
        this.clock = clock;
    }

    public static String code(byte[] secret, Instant time) {
        return code(secret, step(time));
    }

    private static long step(Instant time) {
        return Math.floorDiv(time.getEpochSecond(), SECONDS);
    }

    private static String code(byte[] secret, long step) {
        try {
            Mac mac = Mac.getInstance("HmacSHA1");
            mac.init(new SecretKeySpec(secret, "HmacSHA1"));
            byte[] hash = mac.doFinal(ByteBuffer.allocate(Long.BYTES).putLong(step).array());
            int place = hash[hash.length - 1] & 0xF;
            int number = ByteBuffer.wrap(hash).getInt(place) & Integer.MAX_VALUE;
            return "%06d".formatted(number % 1_000_000);
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }

    public synchronized boolean check(String code) {
        String digits = code == null ? "" : code.replace(" ", "");
        if (!digits.matches("[0-9]{6}")) {
            return false;
        }
        long now = step(clock.instant());
        for (long step = now - 1; step <= now + 1; step++) {
            if (step > lastUsed && same(digits, code(secret, step))) {
                lastUsed = step;
                return true;
            }
        }
        return false;
    }

    private static boolean same(String a, String b) {
        return MessageDigest.isEqual(a.getBytes(StandardCharsets.US_ASCII), b.getBytes(StandardCharsets.US_ASCII));
    }
}
