package dojo;

/** Anything that stops at the toll booth. */
public sealed interface Vehicle {
    record Motorbike(boolean electric) implements Vehicle {}

    record Car(int people) implements Vehicle {
        public Car {
            if (people < 1 || people > 9) {
                throw new IllegalArgumentException("a car has 1 to 9 people, not " + people);
            }
        }
    }

    record Truck(int axles, double tonnes) implements Vehicle {
        public Truck {
            if (axles < 2 || tonnes <= 0) {
                throw new IllegalArgumentException("impossible truck: " + axles + " axles, " + tonnes + " t");
            }
        }
    }
}
