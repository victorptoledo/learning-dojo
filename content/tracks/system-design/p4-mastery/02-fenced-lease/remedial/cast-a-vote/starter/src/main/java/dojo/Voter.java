package dojo;

/** One server that can vote. */
public class Voter {
    public Voter(int term, String votedFor, long lastTerm, long lastIndex) {
        // todo
    }

    /** Is the answer yes? */
    public boolean ask(Request request) {
        throw new UnsupportedOperationException("todo ask");
    }

    public int term() {
        throw new UnsupportedOperationException("todo term");
    }

    public String votedFor() {
        throw new UnsupportedOperationException("todo votedFor");
    }
}
