package dojo;

/** The price of a ride. */
public class Fare {
    private static final long FIRST_ZONE = 200;
    private static final long NEAR_ZONE = 80;
    private static final long FAR_ZONE = 40;
    private static final int NEAR_ZONES = 4;
    private static final long NIGHT = 150;
    private static final long CARD_DISCOUNT = 20;
    private static final long CARD_STEP = 5;

    public static long of(Ride ride) {
        long full = zones(ride.zones()) + (ride.night() ? NIGHT : 0);
        long price = ride.passenger().discount(full);
        return ride.card() ? withCard(price) : price;
    }

    private static long zones(int zones) {
        int near = Math.min(zones - 1, NEAR_ZONES);
        int far = zones - 1 - near;
        return FIRST_ZONE + near * NEAR_ZONE + far * FAR_ZONE;
    }

    private static long withCard(long price) {
        return (price - CARD_DISCOUNT) / CARD_STEP * CARD_STEP;
    }
}
