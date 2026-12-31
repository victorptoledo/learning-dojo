package dojo;

/** What the client does next. */
public record Action(Kind kind, String detail) {
    public enum Kind {
        DONE,
        USE_COPY,
        FOLLOW,
        LOG_IN,
        RETRY,
        ASK,
        GIVE_UP
    }
}
