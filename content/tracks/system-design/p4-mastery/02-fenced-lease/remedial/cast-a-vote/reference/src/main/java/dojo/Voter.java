package dojo;

/** One server that can vote. */
public class Voter {
    private final long lastTerm;
    private final long lastIndex;
    private int term;
    private String votedFor;

    public Voter(int term, String votedFor, long lastTerm, long lastIndex) {
        this.term = term;
        this.votedFor = votedFor;
        this.lastTerm = lastTerm;
        this.lastIndex = lastIndex;
    }

    /** Is the answer yes? */
    public boolean ask(Request request) {
        if (request.term() < term) {
            return false;
        }
        if (request.term() > term) {
            term = request.term();
            votedFor = null;
        }
        boolean free = votedFor == null || votedFor.equals(request.candidate());
        if (!free || !upToDate(request)) {
            return false;
        }
        votedFor = request.candidate();
        return true;
    }

    private boolean upToDate(Request request) {
        return request.lastTerm() > lastTerm || request.lastTerm() == lastTerm && request.lastIndex() >= lastIndex;
    }

    public int term() {
        return term;
    }

    public String votedFor() {
        return votedFor;
    }
}
