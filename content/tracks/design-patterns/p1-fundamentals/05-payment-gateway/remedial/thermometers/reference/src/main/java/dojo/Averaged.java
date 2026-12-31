package dojo;

/** The mean of several readings. */
public class Averaged implements Thermometer {
    private final Thermometer inner;
    private final int readings;

    public Averaged(Thermometer inner, int readings) {
        this.inner = inner;
        this.readings = readings;
    }

    @Override
    public double celsius() {
        double sum = 0;
        for (int i = 0; i < readings; i++) {
            sum += inner.celsius();
        }
        return sum / readings;
    }
}
