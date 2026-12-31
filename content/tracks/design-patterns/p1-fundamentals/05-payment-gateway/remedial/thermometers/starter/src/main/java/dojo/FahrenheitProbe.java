package dojo;

/** The class of the factory. Do not change it. */
public class FahrenheitProbe {
    private final int reading;

    public FahrenheitProbe(int reading) {
        this.reading = reading;
    }

    /** Tenths of a degree Fahrenheit, or -9999 when the probe is broken. */
    public int readTenthsF() {
        return reading;
    }
}
