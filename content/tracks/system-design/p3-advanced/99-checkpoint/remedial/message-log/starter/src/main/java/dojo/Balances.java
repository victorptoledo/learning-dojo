package dojo;

import java.util.List;

/** Reads amounts from the log and books each one once. */
public class Balances {
    public Balances(MessageLog log, String group) {
        // todo
    }

    /** Books the next messages of a partition and returns how many. */
    public int run(int partition) {
        throw new UnsupportedOperationException("todo run");
    }

    public long of(String account) {
        throw new UnsupportedOperationException("todo of");
    }

    public List<Message> broken() {
        throw new UnsupportedOperationException("todo broken");
    }
}
