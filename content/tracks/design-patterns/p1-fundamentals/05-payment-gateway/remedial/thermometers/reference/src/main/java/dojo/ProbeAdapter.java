package dojo;

/** A probe of the factory as a Thermometer. */
public class ProbeAdapter implements Thermometer {
    private static final int BROKEN = -9999;

    private final FahrenheitProbe probe;

    public ProbeAdapter(FahrenheitProbe probe) {
        this.probe = probe;
    }

    @Override
    public double celsius() {
        int tenths = probe.readTenthsF();
        if (tenths == BROKEN) {
            throw new IllegalStateException("probe is broken");
        }
        return (tenths / 10.0 - 32) * 5 / 9;
    }
}
