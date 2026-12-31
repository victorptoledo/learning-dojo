package dojo;

import java.nio.charset.StandardCharsets;
import java.security.PublicKey;
import java.time.Instant;
import java.util.Base64;

/** Says that a key belongs to a name. The issuer has signed it. */
public record Certificate(String name, PublicKey key, boolean mayIssue, Instant from, Instant until, String issuer, byte[] signature) {
    /** The bytes that the issuer signs. */
    public byte[] body() {
        String key64 = Base64.getEncoder().encodeToString(key.getEncoded());
        return String.join("\n", name, key64, "" + mayIssue, from.toString(), until.toString(), issuer).getBytes(StandardCharsets.UTF_8);
    }
}
