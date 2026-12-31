package dojo;

/** Anything that stops at the toll booth. */
public sealed interface Vehicle {
    record Motorbike(boolean electric) implements Vehicle {}

    // todo: refuse impossible values in a compact constructor
    record Car(int people) implements Vehicle {}

    // todo: refuse impossible values in a compact constructor
    record Truck(int axles, double tonnes) implements Vehicle {}
}
