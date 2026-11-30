package dojo.overload;

/** How much a request matters when the service is busy. */
public enum Priority {
    /** Checkout, login: refused only when the service is full. */
    CRITICAL,
    /** Ordinary pages and API calls. */
    NORMAL,
    /** Reports, exports, prefetches: the first to go. */
    BATCH
}
