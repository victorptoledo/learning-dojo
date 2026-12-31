package dojo;

import java.util.List;
import java.util.Set;

/** What the commits say about the borders between modules. */
public class History {
    public History(List<Set<String>> commits, int largest) {
        // todo
    }

    public int together(String a, String b) {
        throw new UnsupportedOperationException("todo together");
    }

    public double coupling(String a, String b) {
        throw new UnsupportedOperationException("todo coupling");
    }

    public List<Pair> pairs(int atLeast, double from) {
        throw new UnsupportedOperationException("todo pairs");
    }

    public List<Set<String>> services(int atLeast, double from) {
        throw new UnsupportedOperationException("todo services");
    }
}
