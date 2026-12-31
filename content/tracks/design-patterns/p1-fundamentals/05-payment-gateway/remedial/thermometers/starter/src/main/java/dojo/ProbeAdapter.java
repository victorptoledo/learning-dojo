package dojo;

/** A probe of the factory as a Thermometer. */
public class ProbeAdapter implements Thermometer {
    public ProbeAdapter(FahrenheitProbe probe) {
        // todo
    }

    @Override
    public double celsius() {
        throw new UnsupportedOperationException("todo ProbeAdapter");
    }
}
