package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.Arrays;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

class RestDaysGradingTest {
    /** Tries every set of days. */
    static long slow(int[] pay) {
        long most = 0;
        for (int set = 0; set < 1 << pay.length; set++) {
            if ((set & (set << 1)) == 0) {
                long sum = 0;
                for (int day = 0; day < pay.length; day++) {
                    sum += (set >> day & 1) * pay[day];
                }
                most = Math.max(most, sum);
            }
        }
        return most;
    }

    @Test
    void few_days() {
        assertEquals(0, RestDays.most(new int[] {}));
        assertEquals(List.of(), RestDays.days(new int[] {}));
        assertEquals(List.of(0), RestDays.days(new int[] {5}));
        assertEquals(List.of(1), RestDays.days(new int[] {8, 9, 1}));
        assertEquals(List.of(0, 3), RestDays.days(new int[] {9, 1, 1, 9}));
    }

    @Test
    void the_same_money_means_rest() {
        assertEquals(List.of(), RestDays.days(new int[] {0, 0, 0}));
        assertEquals(List.of(0), RestDays.days(new int[] {5, 5}));
        assertEquals(List.of(0), RestDays.days(new int[] {5, 5, 0}));
    }

    @Test
    void the_same_as_trying_everything_and_the_days_fit() {
        Random random = new Random(9);
        for (int round = 0; round < 300; round++) {
            int[] pay = random.ints(random.nextInt(1, 11), 0, 12).toArray();
            long expected = slow(pay);
            assertEquals(expected, RestDays.most(pay), Arrays.toString(pay));
            List<Integer> days = RestDays.days(pay);
            assertEquals(expected, days.stream().mapToLong(day -> pay[day]).sum(), Arrays.toString(pay) + " " + days);
            for (int i = 1; i < days.size(); i++) {
                assertTrue(days.get(i) - days.get(i - 1) >= 2, "no rest between " + days);
            }
        }
    }

    @Test
    void a_very_long_career() {
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            int[] pay = new int[1_000_000];
            Arrays.fill(pay, 2_000_000_000);
            assertEquals(500_000L * 2_000_000_000L, RestDays.most(pay));
            assertEquals(500_000, RestDays.days(pay).size());
        });
    }
}
