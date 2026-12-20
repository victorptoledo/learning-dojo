package dojo.moderation;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Random;
import java.util.Set;
import org.junit.jupiter.api.Test;

class Stage3SuffixTest {

    static int[] slowSuffixArray(String s) {
        Integer[] order = new Integer[s.length()];
        for (int i = 0; i < order.length; i++) {
            order[i] = i;
        }
        Arrays.sort(order, (x, y) -> s.substring(x).compareTo(s.substring(y)));
        return Arrays.stream(order).mapToInt(Integer::intValue).toArray();
    }

    static String slowLongestCommon(String a, String b) {
        for (int length = Math.min(a.length(), b.length()); length > 0; length--) {
            for (int start = 0; start + length <= a.length(); start++) {
                if (b.contains(a.substring(start, start + length))) {
                    return a.substring(start, start + length);
                }
            }
        }
        return "";
    }

    @Test
    void bananaSuffixes() {
        int[] sa = SuffixArray.build("banana");
        assertArrayEquals(new int[] {5, 3, 1, 0, 4, 2}, sa);
        assertArrayEquals(new int[] {0, 1, 3, 0, 0, 2}, SuffixArray.lcp("banana", sa));
    }

    @Test
    void tinyInputs() {
        assertArrayEquals(new int[0], SuffixArray.build(""));
        assertArrayEquals(new int[] {0}, SuffixArray.build("z"));
        assertArrayEquals(new int[] {2, 1, 0}, SuffixArray.build("aaa"));
        assertArrayEquals(new int[] {0, 1, 2}, SuffixArray.lcp("aaa", new int[] {2, 1, 0}));
    }

    @Test
    void distinctSubstrings() {
        assertEquals(15, SuffixArray.distinctSubstrings("banana"));
        assertEquals(3, SuffixArray.distinctSubstrings("aaa"));
        assertEquals(0, SuffixArray.distinctSubstrings(""));
    }

    @Test
    void longestCommonPicksTheEarliestInTheFirstText() {
        assertEquals("bana", SuffixArray.longestCommon("banana", "cabana"));
        assertEquals("ab", SuffixArray.longestCommon("abxcd", "cdyab"));
        assertEquals("", SuffixArray.longestCommon("abc", "xyz"));
        assertEquals("", SuffixArray.longestCommon("", "xyz"));
        assertEquals("Win a FREE ", SuffixArray.longestCommon("Win a FREE phone", "Win a FREE car"));
        assertThrows(IllegalArgumentException.class, () -> SuffixArray.longestCommon("a\u0000", "a"));
    }

    @Test
    void matchesBruteForceOnRandomStrings() {
        Random random = new Random(9);
        for (int run = 0; run < 500; run++) {
            String s = Stage1FilterTest.randomText(random, random.nextInt(0, 30), run % 2 == 0 ? "ab" : "abcé");
            int[] sa = SuffixArray.build(s);
            assertArrayEquals(slowSuffixArray(s), sa, s);
            int[] lcp = SuffixArray.lcp(s, sa);
            for (int i = 1; i < sa.length; i++) {
                int h = 0;
                while (sa[i] + h < s.length() && sa[i - 1] + h < s.length()
                        && s.charAt(sa[i] + h) == s.charAt(sa[i - 1] + h)) {
                    h++;
                }
                assertEquals(h, lcp[i], s + " at " + i);
            }
            Set<String> all = new HashSet<>();
            for (int i = 0; i < s.length(); i++) {
                for (int j = i + 1; j <= s.length(); j++) {
                    all.add(s.substring(i, j));
                }
            }
            assertEquals(all.size(), SuffixArray.distinctSubstrings(s), s);
            String t = Stage1FilterTest.randomText(random, random.nextInt(0, 20), "abc");
            assertEquals(slowLongestCommon(s, t), SuffixArray.longestCommon(s, t), s + " / " + t);
        }
    }

    @Test
    void largeInputsAreFast() {
        Random random = new Random(2);
        String text = Stage1FilterTest.randomText(random, 300_000, "ab");
        String repeated = "abc".repeat(100_000);
        assertTimeoutPreemptively(Duration.ofSeconds(6), () -> {
            int[] sa = SuffixArray.build(text);
            SuffixArray.lcp(text, sa);
            SuffixArray.build(repeated);
            assertEquals(300_000, sa.length);
            // for a period of 3, every length up to n - 2 has 3 different substrings
            assertEquals(3L * 300_000 - 3, SuffixArray.distinctSubstrings(repeated));
        });
    }
}
