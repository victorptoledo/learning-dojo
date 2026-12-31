package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;

class FareGradingTest {
    /** The prices of the old code, so that a change of LegacyFare does not help. */
    static long expected(int code, int zones, boolean night, boolean card) {
        long price = 200 + 80L * Math.min(zones - 1, 4) + 40L * Math.max(0, zones - 5) + (night ? 150 : 0);
        price = switch (code) {
            case 2 -> price / 2;
            case 3 -> price - price * 25 / 100;
            case 4 -> Math.min(400, price - price * 40 / 100);
            default -> price;
        };
        return card ? (price - 20) / 5 * 5 : price;
    }

    void check(Passenger passenger) {
        for (int zones = 1; zones <= 40; zones++) {
            for (boolean night : new boolean[] {false, true}) {
                for (boolean card : new boolean[] {false, true}) {
                    Ride ride = new Ride(passenger, zones, night, card);
                    assertEquals(expected(passenger.ordinal() + 1, zones, night, card), Fare.of(ride), ride.toString());
                }
            }
        }
    }

    @Test
    void adults_and_children_pay_what_they_paid() {
        check(Passenger.ADULT);
        check(Passenger.CHILD);
    }

    @Test
    void students_and_seniors_pay_what_they_paid() {
        check(Passenger.STUDENT);
        check(Passenger.SENIOR);
    }

    @Test
    void the_discount_belongs_to_the_passenger() {
        assertEquals(List.of(1000L, 500L, 750L, 400L), List.of(Passenger.values()).stream().map(p -> p.discount(1000)).toList());
        assertEquals(6, Passenger.SENIOR.discount(9));
        assertEquals(4, Passenger.CHILD.discount(9));
    }

    @Test
    void a_ride_has_at_least_one_zone() {
        assertThrows(IllegalArgumentException.class, () -> new Ride(Passenger.ADULT, 0, false, false));
    }

    @Test
    void nobody_asks_who_it_is_and_numbers_have_names() throws Exception {
        assertEquals(200, Fare.of(new Ride(Passenger.ADULT, 1, false, false)));
        for (String name : List.of("Fare", "Ride")) {
            String code = Files.readString(Path.of("src/main/java/dojo/" + name + ".java"));
            for (String smell : List.of("switch", "instanceof", "ADULT", "CHILD", "STUDENT", "SENIOR", "ordinal", "LegacyFare")) {
                assertFalse(code.contains(smell), name + " still says " + smell);
            }
            boolean naked = code.lines().filter(line -> !line.contains("static final") && !line.strip().startsWith("//") && !line.strip().startsWith("*"))
                    .anyMatch(line -> Pattern.compile("(?<![\\w.])[0-9]{2,}").matcher(line).find());
            assertFalse(naked, name + " has a number without a name");
        }
        assertTrue(Passenger.class.isEnum());
    }
}
