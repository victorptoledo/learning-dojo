package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Random;
import org.junit.jupiter.api.Test;

class CarouselGradingTest {
    static String random(Random random, int length) {
        return random.ints(length, 'a', 'c').collect(StringBuilder::new, StringBuilder::appendCodePoint, StringBuilder::append).toString();
    }

    @Test
    void turning_like_a_slow_person() {
        Random random = new Random(21);
        for (int round = 0; round < 1_000; round++) {
            String text = random(random, random.nextInt(0, 8));
            String shown = random(random, random.nextInt(4) == 0 ? random.nextInt(0, 8) : text.length());
            int expected = -1;
            for (int steps = Math.max(0, text.length() - 1); steps >= 0; steps--) {
                if ((text.substring(steps) + text.substring(0, steps)).equals(shown)) {
                    expected = steps;
                }
            }
            assertEquals(expected, Carousel.turned(text, shown), text + " to " + shown);
        }
    }

    @Test
    void a_part_of_the_circle_is_not_enough() {
        assertEquals(-1, Carousel.turned("carousel", "sel"));
        assertEquals(-1, Carousel.turned("", "a"));
        assertEquals(-1, Carousel.turned("ab", "abab"));
        assertEquals(0, Carousel.turned("same", "same"));
    }

    @Test
    void the_shortest_sign() {
        Random random = new Random(22);
        for (int round = 0; round < 1_000; round++) {
            String text = random(random, random.nextInt(1, 9));
            String expected = text + text;
            for (int more = text.length(); more > 0; more--) {
                String sign = text + text.substring(text.length() - more);
                if (sign.startsWith(text) && sign.endsWith(text)) {
                    expected = sign;
                }
            }
            assertEquals(expected, Carousel.shortestSign(text), "for " + text);
        }
        assertEquals("", Carousel.shortestSign(""));
        assertEquals("abcabcab", Carousel.shortestSign("abcab"));
    }

    @Test
    void long_texts_with_many_false_starts() {
        assertTimeoutPreemptively(Duration.ofSeconds(8), () -> {
            String start = "a".repeat(300_000);
            assertEquals(150_000, Carousel.turned(start + "b", "a".repeat(150_000) + "b" + "a".repeat(150_000)));
            assertEquals(-1, Carousel.turned(start + "bb", "a".repeat(150_000) + "b" + "a".repeat(150_000) + "b"));
            assertEquals(600_002, Carousel.shortestSign(start + "b").length());
            assertEquals(300_001, Carousel.shortestSign(start).length());
        });
    }
}
