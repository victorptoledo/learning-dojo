package dojo;

import dojo.Vehicle.Car;
import dojo.Vehicle.Motorbike;
import dojo.Vehicle.Truck;
import java.util.List;

/** Prices at the toll booth, in cents. */
public final class Toll {
    private Toll() {}

    /** The price of one vehicle. */
    public static int cents(Vehicle vehicle) {
        return switch (vehicle) {
            case Motorbike(boolean electric) when electric -> 0;
            case Motorbike(_) -> 100;
            case Car(int people) when people >= 3 -> 150;
            case Car(_) -> 250;
            case Truck(int axles, double tonnes) when tonnes > 20 -> 400 * axles + 1000;
            case Truck(int axles, _) -> 400 * axles;
        };
    }

    /** What kind of vehicle it is. */
    public static String name(Vehicle vehicle) {
        return switch (vehicle) {
            case Motorbike(_) -> "motorbike";
            case Car(_) -> "car";
            case Truck(_, double tonnes) when tonnes > 20 -> "heavy truck";
            case Truck(_, _) -> "truck";
        };
    }

    /** The price of all of them. */
    public static int total(List<Vehicle> vehicles) {
        int sum = 0;
        for (Vehicle vehicle : vehicles) {
            sum += cents(vehicle);
        }
        return sum;
    }
}
