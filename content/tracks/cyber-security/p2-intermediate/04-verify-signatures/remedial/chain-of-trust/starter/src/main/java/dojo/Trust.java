package dojo;

import java.security.PublicKey;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** Checks a chain of certificates up to a root. */
public class Trust {
    public Trust(Map<String, PublicKey> roots) {
        // todo
    }

    /** The first problem, or empty when the chain can be trusted. */
    public Optional<String> problem(List<Certificate> chain, String host, Instant now) {
        throw new UnsupportedOperationException("todo problem");
    }
}
