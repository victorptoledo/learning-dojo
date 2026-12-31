package dojo;

import java.time.Clock;
import java.time.Duration;

/** Gives the same answer again for a while. */
public class Cached implements Thermometer {
    public Cached(Thermometer inner, Duration age, Clock clock) {
        // todo
    }

    @Override
    public double celsius() {
        throw new UnsupportedOperationException("todo Cached");
    }
}
