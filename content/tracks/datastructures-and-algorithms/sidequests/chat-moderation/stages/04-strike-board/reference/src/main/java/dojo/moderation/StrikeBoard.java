package dojo.moderation;

/**
 * Strikes per user, changed and asked about by ranges of user ids: a segment tree with lazy
 * propagation for "add" and "reset". See README.md.
 */
public final class StrikeBoard {
    private final int n;
    private final long[] max;
    private final long[] add;       // pending add for the children
    private final boolean[] reset;  // pending reset to 0 for the children, before the add

    public StrikeBoard(int users) {
        if (users < 1) {
            throw new IllegalArgumentException("need at least one user");
        }
        n = users;
        max = new long[4 * users];
        add = new long[4 * users];
        reset = new boolean[4 * users];
    }

    public int users() {
        return n;
    }

    /** Adds k (which may be negative) to the strikes of every user in [lo, hi). */
    public void addStrikes(int lo, int hi, long k) {
        check(lo, hi);
        if (lo < hi) {
            update(1, 0, n, lo, hi, false, k);
        }
    }

    /** Sets the strikes of every user in [lo, hi) to 0. */
    public void reset(int lo, int hi) {
        check(lo, hi);
        if (lo < hi) {
            update(1, 0, n, lo, hi, true, 0);
        }
    }

    public long get(int user) {
        check(user, user + 1);
        return max(user, user + 1);
    }

    /** The most strikes of a user in [lo, hi); the range must not be empty. */
    public long max(int lo, int hi) {
        check(lo, hi);
        if (lo == hi) {
            throw new IllegalArgumentException("empty range");
        }
        return query(1, 0, n, lo, hi);
    }

    /** The smallest user id in [from, n) with at least `threshold` strikes, or -1. */
    public int firstAtLeast(int from, long threshold) {
        check(from, n);
        return first(1, 0, n, from, threshold);
    }

    private void check(int lo, int hi) {
        if (lo < 0 || hi > n || lo > hi) {
            throw new IndexOutOfBoundsException("bad range [" + lo + ", " + hi + ") of " + n);
        }
    }

    private void apply(int node, boolean doReset, long k) {
        if (doReset) {
            max[node] = 0;
            add[node] = 0;
            reset[node] = true;
        }
        max[node] += k;
        add[node] += k;
    }

    private void push(int node) {
        if (reset[node] || add[node] != 0) {
            apply(2 * node, reset[node], add[node]);
            apply(2 * node + 1, reset[node], add[node]);
            reset[node] = false;
            add[node] = 0;
        }
    }

    private void update(int node, int nodeLo, int nodeHi, int lo, int hi, boolean doReset, long k) {
        if (hi <= nodeLo || nodeHi <= lo) {
            return;
        }
        if (lo <= nodeLo && nodeHi <= hi) {
            apply(node, doReset, k);
            return;
        }
        push(node);
        int mid = (nodeLo + nodeHi) >>> 1;
        update(2 * node, nodeLo, mid, lo, hi, doReset, k);
        update(2 * node + 1, mid, nodeHi, lo, hi, doReset, k);
        max[node] = Math.max(max[2 * node], max[2 * node + 1]);
    }

    private long query(int node, int nodeLo, int nodeHi, int lo, int hi) {
        if (lo <= nodeLo && nodeHi <= hi) {
            return max[node];
        }
        push(node);
        int mid = (nodeLo + nodeHi) >>> 1;
        if (hi <= mid) {
            return query(2 * node, nodeLo, mid, lo, hi);
        }
        if (lo >= mid) {
            return query(2 * node + 1, mid, nodeHi, lo, hi);
        }
        return Math.max(query(2 * node, nodeLo, mid, lo, hi), query(2 * node + 1, mid, nodeHi, lo, hi));
    }

    private int first(int node, int nodeLo, int nodeHi, int from, long threshold) {
        if (nodeHi <= from || max[node] < threshold) {
            return -1;
        }
        if (nodeHi - nodeLo == 1) {
            return nodeLo;
        }
        push(node);
        int mid = (nodeLo + nodeHi) >>> 1;
        int left = first(2 * node, nodeLo, mid, from, threshold);
        return left >= 0 ? left : first(2 * node + 1, mid, nodeHi, from, threshold);
    }
}
