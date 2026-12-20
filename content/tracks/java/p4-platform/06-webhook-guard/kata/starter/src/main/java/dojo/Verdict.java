package dojo;

/** Given: what WebhookVerifier.verify says about a request. */
public enum Verdict {
    VALID,
    MALFORMED,
    STALE,
    FORGED
}
