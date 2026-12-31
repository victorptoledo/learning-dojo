package dojo;

import java.time.Clock;
import java.time.Instant;

/** The six digits of an authenticator app. */
public class Totp {
    public static String code(byte[] secret, Instant time) {
        throw new UnsupportedOperationException("todo code");
    }

    public Totp(byte[] secret, Clock clock) {
        // todo
    }

    public boolean check(String code) {
        throw new UnsupportedOperationException("todo check");
    }
}
