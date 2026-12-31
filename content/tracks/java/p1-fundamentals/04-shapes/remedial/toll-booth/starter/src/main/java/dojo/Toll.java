package dojo;

import java.util.List;

/** Prices at the toll booth, in cents. */
public final class Toll {
    private Toll() {}

    /** The price of one vehicle. */
    public static int cents(Vehicle vehicle) {
        throw new UnsupportedOperationException("todo cents of " + vehicle);
    }

    /** What kind of vehicle it is. */
    public static String name(Vehicle vehicle) {
        throw new UnsupportedOperationException("todo name of " + vehicle);
    }

    /** The price of all of them. */
    public static int total(List<Vehicle> vehicles) {
        throw new UnsupportedOperationException("todo total of " + vehicles.size() + " vehicles");
    }
}
