package dojo.moderation;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

class Stage2MaskTest {

    @Test
    void lookAlikeCharactersAreFolded() {
        WordFilter filter = new WordFilter(List.of("scam", "free"));
        assertEquals(List.of(new Match(4, "scam")), filter.findAll("big $C4M here"));
        assertEquals(List.of(new Match(0, "free")), filter.findAll("FR33 money"));
        assertEquals(List.of(new Match(2, "scam")), filter.findAll("a 5c@m"));
    }

    @Test
    void wordsAreFoldedToo() {
        WordFilter filter = new WordFilter(List.of("b4d", "h0t"));
        assertEquals(List.of(new Match(0, "bad"), new Match(4, "hot")), filter.findAll("BAD hot"));
        assertEquals(List.of(new Match(0, "hot")), filter.findAll("h07"));
    }

    @Test
    void maskCoversEveryMatchedCharacter() {
        WordFilter filter = new WordFilter(List.of("he", "she", "hers"));
        assertEquals("u*****", filter.mask("ushers"));
        assertEquals("Hi, ***!", new WordFilter(List.of("you")).mask("Hi, Y0U!"));
        assertEquals("clean text", filter.mask("clean text"));
        assertEquals("", filter.mask(""));
    }

    @Test
    void coveredLengthCountsEachCharacterOnce() {
        WordFilter filter = new WordFilter(List.of("aa", "aaa"));
        assertEquals(5, filter.coveredLength("aaaaa"));
        assertEquals(0, filter.coveredLength("a a a"));
        assertEquals(4, filter.coveredLength("aa*aa"));
        assertEquals(4, new WordFilter(List.of("x")).coveredLength("x*x*x*x"));
    }

    @Test
    void maskMatchesBruteForce() {
        Random random = new Random(5);
        for (int run = 0; run < 300; run++) {
            List<String> words = List.of(Stage1FilterTest.randomText(random, random.nextInt(1, 4), "ab"),
                    Stage1FilterTest.randomText(random, random.nextInt(1, 4), "ab4"));
            String text = Stage1FilterTest.randomText(random, random.nextInt(0, 30), "ab4@ *");
            WordFilter filter = new WordFilter(words);
            char[] expected = text.toCharArray();
            int covered = 0;
            boolean[] hit = new boolean[text.length()];
            for (Match match : filter.findAll(text)) {
                for (int i = match.start(); i < match.start() + match.word().length(); i++) {
                    hit[i] = true;
                }
            }
            for (int i = 0; i < hit.length; i++) {
                if (hit[i]) {
                    expected[i] = '*';
                    covered++;
                }
            }
            assertEquals(new String(expected), filter.mask(text), words + " in " + text);
            assertEquals(covered, filter.coveredLength(text));
        }
    }

    @Test
    void maskingALongTextIsLinear() {
        WordFilter filter = new WordFilter(List.of("a", "aa", "aaa", "aaaa", "aaaaa"));
        String text = "a".repeat(400_000);
        String masked = assertTimeoutPreemptively(Duration.ofSeconds(5), () -> filter.mask(text));
        assertEquals("*".repeat(400_000), masked);
    }
}
