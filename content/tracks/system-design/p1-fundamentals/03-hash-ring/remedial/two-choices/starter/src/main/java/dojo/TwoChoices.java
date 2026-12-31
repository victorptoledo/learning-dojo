package dojo;

import java.util.List;
import java.util.Optional;
import java.util.function.IntUnaryOperator;

/** A load balancer that compares two random servers. */
public class TwoChoices {
    public TwoChoices(List<String> servers, IntUnaryOperator random) {
        // todo
    }

    public Optional<String> open() {
        throw new UnsupportedOperationException("todo open");
    }

    public void close(String server) {
        throw new UnsupportedOperationException("todo close");
    }

    public void healthy(String server, boolean healthy) {
        throw new UnsupportedOperationException("todo healthy");
    }

    public int openAt(String server) {
        throw new UnsupportedOperationException("todo openAt");
    }
}
