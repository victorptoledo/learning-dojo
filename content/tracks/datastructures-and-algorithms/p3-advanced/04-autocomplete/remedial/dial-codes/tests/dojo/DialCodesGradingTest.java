package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.List;
import java.util.Random;
import java.util.TreeMap;
import org.junit.jupiter.api.Test;

class DialCodesGradingTest {
    static String digits(Random random, int length, int highest) {
        return random.ints(length, 0, highest).collect(StringBuilder::new, StringBuilder::append, StringBuilder::append).toString();
    }

    @Test
    void the_same_as_trying_all_codes() {
        Random random = new Random(8);
        for (int round = 0; round < 200; round++) {
            var codes = new DialCodes();
            var all = new TreeMap<String, String>();
            for (int i = 0; i < 12; i++) {
                String code = digits(random, random.nextInt(1, 5), 3);
                codes.add(code, "place " + i);
                all.put(code, "place " + i);
            }
            for (int i = 0; i < 20; i++) {
                String number = digits(random, random.nextInt(0, 7), 3);
                String expected = null;
                for (var entry : all.entrySet()) {
                    if (number.startsWith(entry.getKey())) {
                        expected = entry.getValue();
                    }
                }
                assertEquals(expected, codes.placeOf(number), number + " with " + all);
                assertEquals(all.keySet().stream().filter(code -> code.startsWith(number)).toList(), codes.codesUnder(number));
            }
        }
    }

    @Test
    void a_code_on_the_way_is_not_enough() {
        var codes = new DialCodes();
        codes.add("5521", "Rio de Janeiro");
        assertNull(codes.placeOf("552"));
        assertNull(codes.placeOf("55 21"));
        assertNull(codes.placeOf(""));
        assertEquals("Rio de Janeiro", codes.placeOf("5521"));
    }

    @Test
    void a_code_can_get_a_new_place() {
        var codes = new DialCodes();
        codes.add("1", "old");
        codes.add("1", "new");
        assertEquals("new", codes.placeOf("123"));
        assertEquals(List.of("1"), codes.codesUnder(""));
    }

    @Test
    void only_digits_are_a_code() {
        for (String wrong : List.of("", "+55", "5 5", "55a", "٣")) {
            var codes = new DialCodes();
            assertThrows(IllegalArgumentException.class, () -> codes.add(wrong, "nowhere"), wrong);
            assertEquals(List.of(), codes.codesUnder(""));
        }
    }

    @Test
    void many_codes_do_not_make_a_call_slower() {
        assertTimeoutPreemptively(Duration.ofSeconds(8), () -> {
            var codes = new DialCodes();
            for (int i = 100_000; i < 300_000; i++) {
                codes.add(Integer.toString(i), "p" + i);
            }
            for (int i = 0; i < 500_000; i++) {
                int code = 100_000 + i % 200_000;
                if (!codes.placeOf(code + "5551234").equals("p" + code)) {
                    throw new AssertionError("wrong place for " + code);
                }
            }
        });
    }
}
