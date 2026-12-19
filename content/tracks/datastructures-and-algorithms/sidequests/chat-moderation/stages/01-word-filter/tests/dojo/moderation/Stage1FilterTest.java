package dojo.moderation;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

class Stage1FilterTest {

    /** Every word at every position, lower-casing A-Z only. */
    static List<Match> slowFindAll(List<String> words, String text) {
        String lower = lowerAscii(text);
        List<Match> matches = new ArrayList<>();
        for (String word : words.stream().map(Stage1FilterTest::lowerAscii).distinct().toList()) {
            for (int i = lower.indexOf(word); i >= 0; i = lower.indexOf(word, i + 1)) {
                matches.add(new Match(i, word));
            }
        }
        matches.sort(Comparator.comparingInt(Match::start).thenComparingInt(m -> m.word().length()));
        return matches;
    }

    static String lowerAscii(String s) {
        StringBuilder out = new StringBuilder();
        for (char c : s.toCharArray()) {
            out.append(c >= 'A' && c <= 'Z' ? (char) (c + 32) : c);
        }
        return out.toString();
    }

    @Test
    void findsOverlappingAndNestedWords() {
        WordFilter filter = new WordFilter(List.of("he", "she", "his", "hers"));
        assertEquals(List.of(new Match(1, "she"), new Match(2, "he"), new Match(2, "hers")),
                filter.findAll("ushers"));
        assertEquals(List.of(new Match(0, "his"), new Match(2, "she"), new Match(3, "he"),
                new Match(3, "hers")), filter.findAll("hishers"));
    }

    @Test
    void repeatsAndOverlapsOfOneWordAllCount() {
        WordFilter filter = new WordFilter(List.of("aa", "a"));
        assertEquals(List.of(new Match(0, "a"), new Match(0, "aa"), new Match(1, "a"),
                new Match(1, "aa"), new Match(2, "a")), filter.findAll("aaa"));
    }

    @Test
    void asciiCaseIsIgnoredAndWordsAreReportedLowerCase() {
        WordFilter filter = new WordFilter(List.of("Spam", "SPAM", "ham"));
        assertEquals(List.of(new Match(4, "spam"), new Match(13, "ham")),
                filter.findAll("Buy SPAM and HAM"));
        assertEquals(List.of(), new WordFilter(List.of("é")).findAll("É"));
    }

    @Test
    void containsAny() {
        WordFilter filter = new WordFilter(List.of("scam", "fraud"));
        assertTrue(filter.containsAny("a FRAUDulent offer"));
        assertFalse(filter.containsAny("a fair offer"));
        assertFalse(filter.containsAny(""));
    }

    @Test
    void badInputIsRefused() {
        assertThrows(IllegalArgumentException.class, () -> new WordFilter(null));
        assertThrows(IllegalArgumentException.class, () -> new WordFilter(List.of("ok", "")));
        assertThrows(IllegalArgumentException.class,
                () -> new WordFilter(Arrays.asList("ok", null)));
        WordFilter filter = new WordFilter(List.of("x"));
        assertThrows(IllegalArgumentException.class, () -> filter.findAll(null));
        assertEquals(List.of(), new WordFilter(List.of()).findAll("anything"));
    }

    @Test
    void matchesBruteForceOnRandomTexts() {
        Random random = new Random(11);
        for (int run = 0; run < 400; run++) {
            List<String> words = new ArrayList<>();
            for (int w = random.nextInt(1, 8); w > 0; w--) {
                words.add(randomText(random, random.nextInt(1, 5), "abAB"));
            }
            String text = randomText(random, random.nextInt(0, 40), "abcAB");
            assertEquals(slowFindAll(words, text), new WordFilter(words).findAll(text),
                    words + " in " + text);
        }
    }

    @Test
    void oneLongTextAgainstManyWordsIsLinear() {
        Random random = new Random(3);
        List<String> words = new ArrayList<>();
        for (int i = 0; i < 5_000; i++) {
            words.add(randomText(random, random.nextInt(4, 12), "abcdefghij"));
        }
        String text = randomText(random, 2_000_000, "abcdefghijklmnop");
        WordFilter filter = assertTimeoutPreemptively(Duration.ofSeconds(5), () -> new WordFilter(words));
        List<Match> matches = assertTimeoutPreemptively(Duration.ofSeconds(5), () -> filter.findAll(text));
        for (Match match : matches.subList(0, Math.min(200, matches.size()))) {
            assertTrue(text.startsWith(match.word(), match.start()));
        }
        assertEquals(matches.isEmpty(), !filter.containsAny(text));
    }

    static String randomText(Random random, int length, String alphabet) {
        char[] chars = new char[length];
        for (int i = 0; i < length; i++) {
            chars[i] = alphabet.charAt(random.nextInt(alphabet.length()));
        }
        return new String(chars);
    }
}
