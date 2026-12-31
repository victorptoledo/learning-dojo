package dojo;

import java.util.SortedMap;
import java.util.TreeMap;
import java.util.function.BooleanSupplier;

/** Answers whether this service must be restarted or needs a break. */
public class Health {
    public enum Kind {
        LIVE,
        READY,
        INFO
    }

    private final class Check {
        final Kind kind;
        final BooleanSupplier question;
        boolean up = true;
        int failed;
        int good;

        Check(Kind kind, BooleanSupplier question) {
            this.kind = kind;
            this.question = question;
        }

        void run() {
            if (ask()) {
                good++;
                failed = 0;
            } else {
                failed++;
                good = 0;
            }
            if (failed >= downAfter) {
                up = false;
            } else if (good >= upAfter) {
                up = true;
            }
        }

        private boolean ask() {
            try {
                return question.getAsBoolean();
            } catch (RuntimeException e) {
                return false;
            }
        }

        String text() {
            return up ? "up" : failed > 0 ? "down for " + failed + " runs" : "down, getting better";
        }
    }

    private final int downAfter;
    private final int upAfter;
    private final SortedMap<String, Check> checks = new TreeMap<>();
    private boolean started;
    private boolean draining;

    public Health(int downAfter, int upAfter) {
        this.downAfter = downAfter;
        this.upAfter = upAfter;
    }

    public synchronized void add(String name, Kind kind, BooleanSupplier check) {
        if (checks.putIfAbsent(name, new Check(kind, check)) != null) {
            throw new IllegalArgumentException("there is already a check " + name);
        }
    }

    public synchronized void run() {
        checks.values().forEach(Check::run);
        started = true;
    }

    private boolean allUp(Kind kind) {
        return checks.values().stream().allMatch(check -> check.kind != kind || check.up);
    }

    public synchronized boolean live() {
        return allUp(Kind.LIVE);
    }

    public synchronized boolean ready() {
        return started && !draining && allUp(Kind.LIVE) && allUp(Kind.READY);
    }

    public synchronized void drain() {
        draining = true;
    }

    public synchronized SortedMap<String, String> details() {
        SortedMap<String, String> details = new TreeMap<>();
        checks.forEach((name, check) -> details.put(name, check.text()));
        return details;
    }
}
